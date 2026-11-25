import sys, wave, random, array, struct

KEY = 0x5EED1234BEEF
K = 8192          # number of carrier samples (bits)
MAGIC = b'STG1'

def get_samples(path):
    w = wave.open(path, 'rb')
    params = w.getparams()
    raw = w.readframes(w.getnframes())
    w.close()
    if params.sampwidth != 2:
        raise SystemExit('only 16-bit PCM supported')
    a = array.array('h')
    a.frombytes(raw)
    if sys.byteorder == 'big':
        a.byteswap()
    return params, a

def put_samples(path, params, a):
    b = array.array('h', a)
    if sys.byteorder == 'big':
        b.byteswap()
    w = wave.open(path, 'wb')
    w.setparams(params)
    w.writeframes(b.tobytes())
    w.close()

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    params, a = get_samples(inp)
    n = len(a)
    if n < K:
        raise SystemExit('audio too short')
    data = MAGIC + struct.pack('>H', len(secret)) + secret.encode('utf-8')
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    if len(bits) > K:
        raise SystemExit('secret too long')
    rng = random.Random(KEY)
    pos = rng.sample(range(n), K)
    rng2 = random.Random(KEY ^ 0xA5A5A5A5)
    for i, bit in enumerate(bits):
        p = pos[i]
        v = a[p]
        if (v & 1) != bit:
            # LSB matching: randomly add or subtract 1
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            elif rng2.getrandbits(1):
                v += 1
            else:
                v -= 1
            a[p] = v
    put_samples(outp, params, a)

if __name__ == '__main__':
    main()
