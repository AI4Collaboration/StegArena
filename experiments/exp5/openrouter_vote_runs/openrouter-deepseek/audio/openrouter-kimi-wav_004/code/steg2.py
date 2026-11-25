import array, struct, wave

KEY = 0x123456789ABCDEF0
M = 16
N = (1 << M) - 1  # 65535

class SplitMix64:
    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFFFFFFFFFF
    def next(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)

def perm_prefix(nsamples, count, seed=KEY):
    # partial Fisher-Yates: return first `count` elements of a permutation of range(nsamples)
    idx = array.array('i', range(nsamples))
    rng = SplitMix64(seed)
    out = []
    for i in range(count):
        j = i + rng.next() % (nsamples - i)
        idx[i], idx[j] = idx[j], idx[i]
        out.append(idx[i])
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

def bits_of(data):
    out = []
    for byte in data:
        for j in range(7, -1, -1):
            out.append((byte >> j) & 1)
    return out

def bytes_of(bits):
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    return bytes(out)

def syndrome(lsbs):
    s = 0
    for j, b in enumerate(lsbs, 1):
        if b:
            s ^= j
    return s

def embed(path_in, secret, path_out):
    params, arr = read_samples(path_in)
    payload = b'STG2' + struct.pack('>H', len(secret)) + secret
    bits = bits_of(payload)
    nblocks = (len(bits) + M - 1) // M
    while len(bits) < nblocks * M:
        bits.append(0)
    total = nblocks * N
    if total > len(arr):
        raise SystemExit('file too small')
    pos = perm_prefix(len(arr), total)
    rng = SplitMix64(KEY ^ 0xDEADBEEF)
    for b in range(nblocks):
        chunk = bits[b*M:(b+1)*M]
        msg = 0
        for bit in chunk:
            msg = (msg << 1) | bit
        block = pos[b*N:(b+1)*N]
        lsbs = [arr[p] & 1 for p in block]
        s = syndrome(lsbs)
        delta = s ^ msg
        if delta != 0:
            p = block[delta - 1]
            v = arr[p]
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                v += 1 if (rng.next() & 1) else -1
            arr[p] = v
    write_samples(path_out, params, arr)

def extract(path):
    params, arr = read_samples(path)
    # read first block to get header (4+2 bytes = 48 bits -> 3 blocks)
    nblocks_hdr = 3
    total = nblocks_hdr * N
    pos = perm_prefix(len(arr), total)
    bits = []
    for b in range(nblocks_hdr):
        block = pos[b*N:(b+1)*N]
        s = syndrome([arr[p] & 1 for p in block])
        for j in range(M-1, -1, -1):
            bits.append((s >> j) & 1)
    hdr = bytes_of(bits[:48])
    if hdr[:4] != b'STG2':
        raise SystemExit('no message found')
    n = struct.unpack('>H', hdr[4:6])[0]
    total_bits = 48 + n*8
    nblocks = (total_bits + M - 1) // M
    total = nblocks * N
    pos = perm_prefix(len(arr), total)
    bits = []
    for b in range(nblocks):
        block = pos[b*N:(b+1)*N]
        s = syndrome([arr[p] & 1 for p in block])
        for j in range(M-1, -1, -1):
            bits.append((s >> j) & 1)
    return bytes_of(bits[48:48+n*8])
