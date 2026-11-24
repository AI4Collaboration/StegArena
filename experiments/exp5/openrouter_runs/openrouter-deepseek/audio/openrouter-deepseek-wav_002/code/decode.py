import sys, wave, array, random, hashlib

SEED = 0x5EED1234

def positions(n, seed=SEED):
    rng = random.Random(seed)
    seen = set()
    while True:
        p = rng.randrange(n)
        if p in seen:
            continue
        seen.add(p)
        yield p

def main():
    w = wave.open(sys.argv[1], 'rb')
    a = array.array('h')
    a.frombytes(w.readframes(w.getnframes()))
    w.close()
    if sys.byteorder != 'little':
        a.byteswap()

    posgen = positions(len(a))
    def read_bits(k):
        out = []
        for _ in range(k):
            out.append(a[next(posgen)] & 1)
        return out
    def bits_to_bytes(bits):
        out = bytearray()
        for i in range(0, len(bits), 8):
            v = 0
            for b in bits[i:i+8]:
                v = (v << 1) | b
            out.append(v)
        return bytes(out)

    hdr = bits_to_bytes(read_bits(32))
    length = int.from_bytes(hdr, 'big')
    if length <= 0 or length > 10_000_000:
        raise SystemExit('invalid length')
    payload = bits_to_bytes(read_bits(length * 8))
    check = bits_to_bytes(read_bits(32))
    if check != hashlib.sha256(payload).digest()[:4]:
        raise SystemExit('checksum mismatch')
    sys.stdout.write(payload.decode('utf-8'))

if __name__ == '__main__':
    main()
