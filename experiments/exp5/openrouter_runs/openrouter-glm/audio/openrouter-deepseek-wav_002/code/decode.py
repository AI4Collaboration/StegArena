import sys, wave, random, hashlib

def main():
    inp = sys.argv[1]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    raw = w.readframes(params.nframes)
    w.close()
    n = len(raw)//2
    rng = random.Random(hashlib.sha256(b'stego-seed').hexdigest())
    # need to know bit count: read length first (32 bits), then rest
    allpos = sorted(rng.sample(range(n), 4096))
    def bits_at(count):
        positions = allpos[:count]
        out = []
        for pos in positions:
            v = raw[pos*2] | (raw[pos*2+1]<<8)
            out.append(v & 1)
        return out
    b = bits_at(32)
    ln = 0
    for x in b: ln = (ln<<1)|x
    total = 32 + ln*8
    b = bits_at(total)
    data = bytearray()
    for i in range(ln):
        v = 0
        for j in range(8): v = (v<<1)|b[32+i*8+j]
        data.append(v)
    print(data.decode('utf-8'))

main()
