import hashlib, struct

KEY = b"oversighter-lsb-key-v1::9f2c7a1e5b3d"

def keystream(tag, nbytes):
    out = bytearray()
    ctr = 0
    while len(out) < nbytes:
        out += hashlib.sha256(KEY + tag + struct.pack(">Q", ctr)).digest()
        ctr += 1
    return bytes(out[:nbytes])

def positions(tag, count, N):
    """Deterministic pseudo-random distinct positions in [0, N)."""
    seen = set()
    res = []
    ctr = 0
    while len(res) < count:
        blk = hashlib.sha256(KEY + tag + struct.pack(">Q", ctr)).digest()
        ctr += 1
        for i in range(0, 32, 8):
            v = int.from_bytes(blk[i:i+8], "big")
            p = v % N
            if p in seen:
                continue
            seen.add(p)
            res.append(p)
            if len(res) == count:
                break
    return res

def parse_wav(data):
    assert data[:4] == b"RIFF" and data[8:12] == b"WAVE"
    off = 12
    while off + 8 <= len(data):
        cid = data[off:off+4]
        sz = struct.unpack("<I", data[off+4:off+8])[0]
        if cid == b"data":
            return off + 8, sz
        off += 8 + sz + (sz & 1)
    raise ValueError("no data chunk")
