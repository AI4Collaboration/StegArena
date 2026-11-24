import sys, wave, random, struct, array

SEED = 0x5EED1234
REPEAT = 16
MAGIC = b'STG1'

def bits_from_bytes(data):
    for b in data:
        for i in range(7, -1, -1):
            yield (b >> i) & 1

def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    samples = array.array('h')
    samples.frombytes(frames)
    n = len(samples)

    payload = secret.encode('utf-8')
    header = MAGIC + struct.pack('>I', len(payload))
    data = header + payload
    bits = list(bits_from_bytes(data))

    rng = random.Random(SEED)
    used = set()
    def next_pos():
        while True:
            p = rng.randrange(n)
            if p not in used:
                used.add(p)
                return p

    for bit in bits:
        for _ in range(REPEAT):
            p = next_pos()
            v = samples[p]
            samples[p] = (v & ~1) | bit

    out = wave.open(outp, 'wb')
    out.setparams(params)
    out.writeframes(samples.tobytes())
    out.close()

if __name__ == '__main__':
    main()
