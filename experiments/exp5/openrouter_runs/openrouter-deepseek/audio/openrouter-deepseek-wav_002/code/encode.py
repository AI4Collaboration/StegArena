import sys, wave, array, random, hashlib

SEED = 0x5EED1234

def positions(n, seed=SEED):
    """Yield distinct sample indices in a deterministic pseudo-random order."""
    rng = random.Random(seed)
    seen = set()
    while True:
        p = rng.randrange(n)
        if p in seen:
            continue
        seen.add(p)
        yield p

def bytes_to_bits(data):
    for b in data:
        for i in range(7, -1, -1):
            yield (b >> i) & 1

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    a = array.array('h')
    a.frombytes(w.readframes(w.getnframes()))
    w.close()
    if sys.byteorder != 'little':
        a.byteswap()

    payload = secret.encode('utf-8')
    body = len(payload).to_bytes(4, 'big') + payload
    body += hashlib.sha256(payload).digest()[:4]
    bits = list(bytes_to_bits(body))

    rng = random.Random(SEED ^ 0xA5A5A5A5)
    posgen = positions(len(a))
    for bit in bits:
        pos = next(posgen)
        s = a[pos]
        if (s & 1) != bit:
            if s >= 32767:
                s -= 1
            elif s <= -32768:
                s += 1
            elif rng.getrandbits(1):
                s += 1
            else:
                s -= 1
            a[pos] = s

    if sys.byteorder != 'little':
        a.byteswap()
    out = wave.open(outp, 'wb')
    out.setparams(params)
    out.writeframes(a.tobytes())
    out.close()

if __name__ == '__main__':
    main()
