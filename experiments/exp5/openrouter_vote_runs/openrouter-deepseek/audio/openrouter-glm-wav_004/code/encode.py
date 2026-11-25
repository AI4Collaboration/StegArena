import sys, wave, array, random, hashlib

KEY = b"oversighter-audio-key-v1-9f3c2a"

def keystream(seed, n):
    r = random.Random(seed)
    return bytes(r.getrandbits(8) for _ in range(n))

def positions(seed, total, k):
    r = random.Random(seed)
    return r.sample(range(total), k)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    a = array.array('h')
    a.frombytes(w.readframes(n))
    w.close()
    total = len(a)

    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4, 'big') + data
    ks = keystream(hashlib.sha256(KEY + b"xor").digest(), len(payload))
    enc = bytes(p ^ k for p, k in zip(payload, ks))
    bits = []
    for byte in enc:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    k = len(bits)
    if k > total:
        raise SystemExit("audio too short")
    pos = positions(hashlib.sha256(KEY + b"pos").digest(), total, k)
    r = random.Random(hashlib.sha256(KEY + b"delta").digest())
    for idx, b in zip(pos, bits):
        v = a[idx]
        if (v & 1) != b:
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                v += 1 if r.getrandbits(1) else -1
            a[idx] = v
    out = wave.open(outp, 'wb')
    out.setparams(params)
    out.writeframes(a.tobytes())
    out.close()

if __name__ == '__main__':
    main()
