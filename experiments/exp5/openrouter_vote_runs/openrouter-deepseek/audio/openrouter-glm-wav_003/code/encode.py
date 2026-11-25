import sys, wave, random, struct

KEY = 0x5EED1234C0FFEE99
SPACING = 997  # embed roughly one bit per this many samples

def positions(total, n):
    rng = random.Random(KEY)
    # choose n distinct positions spread over the whole file
    # use a random start and random-ish stride to avoid structure
    pos = []
    seen = set()
    while len(pos) < n:
        p = rng.randrange(total)
        if p not in seen:
            seen.add(p)
            pos.append(p)
    return pos

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        frames = bytearray(w.readframes(w.getnframes()))
    nch = params.nchannels
    sw = params.sampwidth
    assert sw == 2, "only 16-bit PCM supported"
    total = len(frames) // 2
    data = secret.encode('utf-8')
    payload = struct.pack('>I', len(data)) + data
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    n = len(bits)
    assert n * SPACING < total, "file too small"
    pos = positions(total, n)
    for p, b in zip(pos, bits):
        off = p * 2
        x = frames[off] | (frames[off+1] << 8)
        if (x & 1) != b:
            # LSB matching: adjust by +/-1 randomly
            if x == 0:
                x = 1
            elif x == 65535:
                x = 65534
            else:
                x = x + 1 if random.Random(KEY ^ p).getrandbits(1) else x - 1
            frames[off] = x & 0xFF
            frames[off+1] = (x >> 8) & 0xFF
    with wave.open(out, 'wb') as w:
        w.setparams(params)
        w.writeframes(bytes(frames))

if __name__ == '__main__':
    main()
