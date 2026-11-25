import sys, wave, array, random, zlib

SEED = 0x5EED1234
REPEAT = 5

def main():
    inp = sys.argv[1]
    w = wave.open(inp, 'rb')
    n = w.getnframes()
    a = array.array('h')
    a.frombytes(w.readframes(n))
    w.close()

    N = len(a)
    rng = random.Random(SEED)
    # consume the whitening keystream exactly as the encoder did
    for _ in range(N):
        rng.getrandbits(1)

    def read_bits(count):
        bits = []
        for _ in range(count):
            votes = 0
            for _ in range(REPEAT):
                idx = rng.randrange(N)
                votes += a[idx] & 1
            bits.append(1 if votes * 2 > REPEAT else 0)
        return bits

    def bits_to_bytes(bits):
        out = bytearray()
        for i in range(0, len(bits) - 7, 8):
            v = 0
            for b in bits[i:i+8]:
                v = (v << 1) | b
            out.append(v)
        return bytes(out)

    header = bits_to_bytes(read_bits(32))
    if header[:2] != b'MS':
        print('ERROR: no message found', file=sys.stderr)
        sys.exit(1)
    length = int.from_bytes(header[2:4], 'big')
    rest = bits_to_bytes(read_bits((length + 4) * 8))
    payload = rest[:length]
    crc = int.from_bytes(rest[length:length+4], 'big')
    frame = header + rest[:length]
    if (zlib.crc32(frame) & 0xffffffff) != crc:
        print('ERROR: crc mismatch', file=sys.stderr)
        sys.exit(1)
    sys.stdout.write(payload.decode('utf-8'))

if __name__ == '__main__':
    main()
