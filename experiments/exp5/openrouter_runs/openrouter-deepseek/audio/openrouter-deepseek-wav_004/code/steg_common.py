import wave, array

MASK = (1 << 64) - 1
SEED = 0x9E3779B97F4A7C15

def xorshift(state):
    state ^= (state << 13) & MASK
    state ^= (state >> 7)
    state ^= (state << 17) & MASK
    return state & MASK

def positions(n, k, seed=SEED):
    state = seed & MASK
    if state == 0:
        state = 0x123456789ABCDEF
    out = []
    seen = set()
    while len(out) < k:
        state = xorshift(state)
        p = state % n
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out, state

def read_wav(path):
    w = wave.open(path, 'rb')
    params = w.getparams()
    n = w.getnframes()
    data = array.array('h')
    data.frombytes(w.readframes(n))
    w.close()
    return params, data

def write_wav(path, params, data):
    w = wave.open(path, 'wb')
    w.setparams(params)
    w.writeframes(data.tobytes())
    w.close()

def bytes_to_bits(b):
    for byte in b:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1

def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        out.append(v)
    return bytes(out)
