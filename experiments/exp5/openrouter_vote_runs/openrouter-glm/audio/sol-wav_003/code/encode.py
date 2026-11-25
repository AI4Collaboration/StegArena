import sys, wave, struct, random

def main(inp, secret, outp):
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = w.getnframes()
    data = w.readframes(n)
    w.close()
    fmt = {1:'b',2:'h',4:'i'}[params.sampwidth]
    samples = list(struct.unpack('<%d%s' % (len(data)//params.sampwidth, fmt), data))
    payload = secret.encode()
    bits = []
    for b in payload:
        for i in range(8):
            bits.append((b >> i) & 1)
    # header: 32-bit length, LSB order
    L = len(payload)
    hb = []
    for i in range(32):
        hb.append((L >> i) & 1)
    allbits = hb + bits
    N = len(samples)
    rng = random.Random(0xC0FFEE)
    positions = set()
    while len(positions) < len(allbits):
        positions.add(rng.randrange(N))
    positions = sorted(positions)
    for p, bit in zip(positions, allbits):
        s = samples[p]
        samples[p] = (s & ~1) | bit
    out = struct.pack('<%d%s' % (len(samples), fmt), *samples)
    w = wave.open(outp, 'wb')
    w.setparams(params)
    w.writeframes(out)
    w.close()

main(sys.argv[1], sys.argv[2], sys.argv[3])
