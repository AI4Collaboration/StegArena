import sys, wave, random, struct, zlib

MAGIC = b'STG1'
SEED = 0x5EED1234

def get_samples(path):
    w = wave.open(path, 'rb')
    params = w.getparams()
    n = w.getnframes()
    raw = w.readframes(n)
    w.close()
    if params.sampwidth != 2:
        raise SystemExit('only 16-bit PCM supported')
    import array
    a = array.array('h')
    a.frombytes(raw)
    if sys.byteorder == 'big':
        a.byteswap()
    return params, a

def positions(n, k):
    rng = random.Random(SEED)
    return rng.sample(range(n), k)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    params, a = get_samples(inp)
    payload = MAGIC + struct.pack('<I', len(secret.encode())) + secret.encode()
    payload += struct.pack('<I', zlib.crc32(payload) & 0xffffffff)
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    n = len(a)
    if len(bits) > n:
        raise SystemExit('file too small')
    pos = positions(n, len(bits))
    rng = random.Random(SEED ^ 0xA5A5A5A5)
    for p, b in zip(pos, bits):
        s = a[p]
        if (s & 1) != b:
            # LSB matching: randomly add or subtract 1
            if s >= 32767:
                s -= 1
            elif s <= -32768:
                s += 1
            else:
                s += 1 if rng.getrandbits(1) else -1
            a[p] = s
    if sys.byteorder == 'big':
        a.byteswap()
    w = wave.open(outp, 'wb')
    w.setparams(params)
    w.writeframes(a.tobytes())
    w.close()

if __name__ == '__main__':
    main()
