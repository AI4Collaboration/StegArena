import array, struct, wave

KEY = 0x9E3779B97F4A7C15
MAGIC = b'STG1'

class SplitMix64:
    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFFFFFFFFFF
    def next(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)

def positions(nsamples, nbits, seed=KEY):
    rng = SplitMix64(seed)
    seen = set()
    out = []
    while len(out) < nbits:
        p = rng.next() % nsamples
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out

def read_samples(path):
    with wave.open(path, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    arr = array.array('h')
    arr.frombytes(raw)
    return params, arr

def write_samples(path, params, arr):
    with wave.open(path, 'wb') as w:
        w.setparams(params)
        w.writeframes(arr.tobytes())

def embed(path_in, secret, path_out):
    params, arr = read_samples(path_in)
    payload = MAGIC + struct.pack('>I', len(secret)) + secret
    bits = []
    for byte in payload:
        for j in range(7, -1, -1):
            bits.append((byte >> j) & 1)
    pos = positions(len(arr), len(bits))
    rng = SplitMix64(KEY ^ 0xDEADBEEF)
    for p, bit in zip(pos, bits):
        s = arr[p]
        if (s & 1) != bit:
            if s >= 32767:
                s -= 1
            elif s <= -32768:
                s += 1
            else:
                s += 1 if (rng.next() & 1) else -1
            arr[p] = s
    write_samples(path_out, params, arr)

def extract(path):
    params, arr = read_samples(path)
    # read header first: magic(4)+len(4)
    hdr_bits = 64
    pos = positions(len(arr), hdr_bits)
    hdr = bytearray()
    for i in range(0, hdr_bits, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | (arr[pos[i+j]] & 1)
        hdr.append(b)
    if bytes(hdr[:4]) != MAGIC:
        raise SystemExit('no message found')
    n = struct.unpack('>I', bytes(hdr[4:8]))[0]
    total = 64 + n*8
    pos = positions(len(arr), total)
    data = bytearray()
    for i in range(64, total, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | (arr[pos[i+j]] & 1)
        data.append(b)
    return bytes(data)
