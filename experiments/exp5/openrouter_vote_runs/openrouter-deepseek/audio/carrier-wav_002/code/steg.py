import hashlib, struct, zlib, wave
from array import array

SEED = b"audio-steg-v1::9f3c1a7e5b2d4086"
MAGIC = b"STG1"
REPEAT = 3


def _stream(seed, tag, n):
    """Deterministic pseudo-random byte stream."""
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(seed + tag + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def _positions(seed, nsamples, count):
    """Deterministic unique sample positions."""
    seen = set()
    pos = []
    i = 0
    while len(pos) < count:
        h = hashlib.sha256(seed + b"pos" + i.to_bytes(8, "big")).digest()
        idx = int.from_bytes(h[:8], "big") % nsamples
        i += 1
        if idx in seen:
            continue
        seen.add(idx)
        pos.append(idx)
    return pos


def _xor(data, key):
    ks = _stream(SEED, b"enc", len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


def _bits(data):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1


def _pack(secret):
    payload = secret.encode("utf-8")
    body = MAGIC + struct.pack(">I", len(payload)) + payload
    body += struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    return _xor(body, SEED)


def _unpack(raw):
    body = _xor(raw, SEED)
    if len(body) < 12 or body[:4] != MAGIC:
        raise ValueError("no steganographic payload found")
    n = struct.unpack(">I", body[4:8])[0]
    if len(body) < 12 + n:
        raise ValueError("truncated payload")
    payload = body[8:8 + n]
    crc = struct.unpack(">I", body[8 + n:12 + n])[0]
    if zlib.crc32(body[:8 + n]) & 0xFFFFFFFF != crc:
        raise ValueError("checksum mismatch")
    return payload.decode("utf-8")


def encode(in_path, secret, out_path):
    with wave.open(in_path, "rb") as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames)
    if struct.pack("=h", 1) != struct.pack("<h", 1):
        samples.byteswap()

    data = _pack(secret)
    bits = list(_bits(data))
    # each bit repeated REPEAT times
    seq = [b for b in bits for _ in range(REPEAT)]
    n = len(samples)
    if len(seq) > n:
        raise ValueError("audio too short for payload")
    pos = _positions(SEED, n, len(seq))
    rnd = _stream(SEED, b"dir", len(seq))

    for j, (idx, bit) in enumerate(zip(pos, seq)):
        v = samples[idx]
        if (v & 1) == bit:
            continue
        if v >= 32767:
            samples[idx] = v - 1
        elif v <= -32768:
            samples[idx] = v + 1
        elif rnd[j] & 1:
            samples[idx] = v + 1
        else:
            samples[idx] = v - 1

    if struct.pack("=h", 1) != struct.pack("<h", 1):
        samples.byteswap()
    with wave.open(out_path, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


def decode(in_path):
    with wave.open(in_path, "rb") as w:
        frames = w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames)
    if struct.pack("=h", 1) != struct.pack("<h", 1):
        samples.byteswap()
    n = len(samples)

    # read enough bits for header, then full payload
    def read_bits(nbits):
        seq_len = nbits * REPEAT
        pos = _positions(SEED, n, seq_len)
        out = []
        for i in range(nbits):
            votes = 0
            for k in range(REPEAT):
                votes += samples[pos[i * REPEAT + k]] & 1
            out.append(1 if votes * 2 > REPEAT else 0)
        return out

    def to_bytes(bitlist):
        res = bytearray()
        for i in range(0, len(bitlist) - 7, 8):
            v = 0
            for b in bitlist[i:i + 8]:
                v = (v << 1) | b
            res.append(v)
        return bytes(res)

    header = to_bytes(read_bits(64))
    body = _xor(header, SEED)
    if body[:4] != MAGIC:
        raise ValueError("no steganographic payload found")
    n_payload = struct.unpack(">I", body[4:8])[0]
    total = 8 + n_payload + 4
    raw = to_bytes(read_bits(total * 8))
    return _unpack(raw)
