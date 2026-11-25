import sys, wave, random, struct

KEY = 0x5EED1234C0FFEE99
SPACING = 997

def positions(total, n):
    rng = random.Random(KEY)
    pos = []
    seen = set()
    while len(pos) < n:
        p = rng.randrange(total)
        if p not in seen:
            seen.add(p)
            pos.append(p)
    return pos

def main():
    inp = sys.argv[1]
    with wave.open(inp, 'rb') as w:
        frames = w.readframes(w.getnframes())
    total = len(frames) // 2
    # read header: 32 bits
    def read_bits(start, count):
        pos = positions(total, start + count)[start:]
        out = []
        for p in pos:
            off = p * 2
            x = frames[off] | (frames[off+1] << 8)
            out.append(x & 1)
        return out
    hb = read_bits(0, 32)
    length = 0
    for b in hb:
        length = (length << 1) | b
    assert 0 < length < 100000, "bad length"
    bits = read_bits(32, length * 8)
    data = bytearray()
    for i in range(0, len(bits), 8):
        v = 0
        for b in bits[i:i+8]:
            v = (v << 1) | b
        data.append(v)
    sys.stdout.write(data.decode('utf-8'))

if __name__ == '__main__':
    main()
