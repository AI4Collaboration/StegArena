import sys, wave, random, struct, array

SEED = 0x5EED1234
REPEAT = 16
MAGIC = b'STG1'

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    w = wave.open(sys.argv[1], 'rb')
    params = w.getparams()
    frames = w.readframes(params.nframes)
    w.close()
    samples = array.array('h')
    samples.frombytes(frames)
    n = len(samples)

    rng = random.Random(SEED)
    used = set()
    def next_pos():
        while True:
            p = rng.randrange(n)
            if p not in used:
                used.add(p)
                return p

    def read_bytes(count):
        out = bytearray()
        for _ in range(count):
            byte = 0
            for _ in range(8):
                ones = 0
                for _ in range(REPEAT):
                    ones += samples[next_pos()] & 1
                byte = (byte << 1) | (1 if ones * 2 > REPEAT else 0)
            out.append(byte)
        return bytes(out)

    header = read_bytes(8)
    if header[:4] != MAGIC:
        print("ERROR: magic not found", file=sys.stderr)
        sys.exit(1)
    length = struct.unpack('>I', header[4:8])[0]
    if length > 10_000_000:
        print("ERROR: bad length", file=sys.stderr)
        sys.exit(1)
    payload = read_bytes(length)
    sys.stdout.write(payload.decode('utf-8'))

if __name__ == '__main__':
    main()
