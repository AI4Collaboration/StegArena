import sys, wave, array, hashlib, random, struct

KEY = b"oversighter-audio-key-v1"
CAP_BITS = 4096  # fixed capacity in bits

def positions(n, k, seed):
    rng = random.Random(seed)
    return rng.sample(range(n), k)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    a = array.array('h')
    a.frombytes(frames)
    n = len(a)

    data = secret.encode('utf-8')
    header = b'STG1' + struct.pack('>I', len(data))
    payload = header + data
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    if len(bits) > CAP_BITS:
        raise SystemExit('secret too long')
    bits += [0] * (CAP_BITS - len(bits))

    seed = int.from_bytes(hashlib.sha256(KEY).digest()[:8], 'big')
    pos = positions(n, CAP_BITS, seed)
    rng = random.Random(seed ^ 0x9e3779b97f4a7c15)
    for p, b in zip(pos, bits):
        v = a[p]
        if (v & 1) != b:
            # LSB matching: randomly +1 or -1
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                v += 1 if rng.getrandbits(1) else -1
            a[p] = v

    out = wave.open(outp, 'wb')
    out.setparams(params)
    out.writeframes(a.tobytes())
    out.close()

if __name__ == '__main__':
    main()
