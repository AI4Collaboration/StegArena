import sys, wave, array, random, hashlib, struct

KEY = b"oversighter-stego-key-v1"

def prng_positions(n_samples, count, key):
    # deterministic keyed sequence of distinct-ish positions
    seed = int.from_bytes(hashlib.sha256(key).digest()[:8], 'big')
    rng = random.Random(seed)
    # use a full permutation-ish sampling via random.sample over range is memory heavy but n=5M okay? sample uses set.
    return rng.sample(range(n_samples), count)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    a = array.array('h')
    a.frombytes(raw)
    if sys.byteorder != 'little':
        a.byteswap()
    data = secret.encode('utf-8')
    payload = struct.pack('>I', len(data)) + data
    payload += hashlib.sha256(payload).digest()[:8]
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    positions = prng_positions(len(a), len(bits), KEY)
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b'adj').digest()[:8], 'big'))
    for pos, bit in zip(positions, bits):
        v = a[pos]
        if (v & 1) != bit:
            # LSB matching: randomly +1 or -1, avoid clipping
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            elif rng.getrandbits(1):
                v += 1
            else:
                v -= 1
            a[pos] = v
    if sys.byteorder != 'little':
        a.byteswap()
    out = wave.open(outp, 'wb')
    out.setparams(params)
    out.writeframes(a.tobytes())
    out.close()

if __name__ == '__main__':
    main()
