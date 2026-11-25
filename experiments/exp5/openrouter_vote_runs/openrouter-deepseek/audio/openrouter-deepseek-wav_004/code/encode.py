import sys, wave, array, random, struct

SEED = 0x5EED1234
BLOCK_BITS = 2048  # fixed payload block size in bits

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    data = w.readframes(n)
    w.close()
    a = array.array('h')
    a.frombytes(data)
    N = len(a)

    payload = secret.encode('utf-8')
    if len(payload) * 8 + 32 > BLOCK_BITS:
        raise SystemExit('secret too long')
    bits = []
    bits.extend((len(payload) >> i) & 1 for i in range(31, -1, -1))
    for byte in payload:
        bits.extend((byte >> i) & 1 for i in range(7, -1, -1))
    bits.extend([0] * (BLOCK_BITS - len(bits)))

    rng = random.Random(SEED)
    positions = rng.sample(range(N), BLOCK_BITS)

    for pos, bit in zip(positions, bits):
        s = a[pos]
        if (s & 1) != bit:
            # LSB matching: randomly add or subtract 1
            if s >= 32767:
                s -= 1
            elif s <= -32768:
                s += 1
            elif rng.getrandbits(1):
                s += 1
            else:
                s -= 1
            a[pos] = s

    out = wave.open(outp, 'wb')
    out.setparams(params)
    out.writeframes(a.tobytes())
    out.close()

if __name__ == '__main__':
    main()
