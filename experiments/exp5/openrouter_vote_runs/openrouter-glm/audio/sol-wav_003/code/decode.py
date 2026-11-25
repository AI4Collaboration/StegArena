import sys, wave, struct, random

def main(f):
    w = wave.open(f, 'rb')
    params = w.getparams()
    data = w.readframes(w.getnframes())
    w.close()
    fmt = {1:'b',2:'h',4:'i'}[params.sampwidth]
    samples = struct.unpack('<%d%s' % (len(data)//params.sampwidth, fmt), data)
    N = len(samples)
    rng = random.Random(0xC0FFEE)
    # generate enough positions: need 32 + 8*maxlen; generate lazily
    positions = set()
    # first get 32 header bits
    while len(positions) < 32:
        positions.add(rng.randrange(N))
    ps = sorted(positions)
    L = 0
    for i,p in enumerate(ps):
        L |= (samples[p] & 1) << i
    need = 32 + 8*L
    while len(positions) < need:
        positions.add(rng.randrange(N))
    ps = sorted(positions)[:need]
    bits = [samples[p] & 1 for p in ps[32:]]
    out = bytearray()
    for i in range(L):
        v = 0
        for j in range(8):
            v |= bits[i*8+j] << j
        out.append(v)
    print(out.decode())

main(sys.argv[1])
