import sys, wave, random, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    w = wave.open(inp)
    nch, sw, fr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    raw = bytearray(w.readframes(nf))
    w.close()
    assert sw == 2
    nsamp = len(raw)//2
    bits = []
    for b in data:
        for i in range(7,-1,-1):
            bits.append((b>>i)&1)
    hdr = []
    L = len(data)
    for i in range(31,-1,-1):
        hdr.append((L>>i)&1)
    allbits = hdr + bits
    REPS = 20
    rng = random.Random(20240607)
    positions = rng.sample(range(nsamp), len(allbits)*REPS)
    k = 0
    for bit in allbits:
        for r in range(REPS):
            p = positions[k]; k += 1
            off = p*2
            v = raw[off] | (raw[off+1]<<8)
            if v >= 32768: v -= 65536
            cur = v & 1
            if cur != bit:
                if v == 32767: nv = v-1
                elif v == -32768: nv = v+1
                else:
                    nv = v+1 if rng.random()<0.5 else v-1
                if nv < 0: nv += 65536
                raw[off] = nv & 255
                raw[off+1] = (nv>>8) & 255
    # re-encode as 32-bit float WAV
    samples = struct.unpack('<%dh' % (len(raw)//2), bytes(raw))
    floats = struct.pack('<%df' % len(samples), *[s/32768.0 for s in samples])
    o = wave.open(outp,'wb')
    o.setnchannels(nch); o.setsampwidth(4); o.setframerate(fr)
    o.setnframes(len(samples)//nch)
    o.writeframesraw(floats)
    o.close()

main()
