import sys, wave, array, random
TOTAL = 32 + 8*4096
def positions(n):
    rng = random.Random(1234567)
    seen=set(); pos=[]
    while len(seen)<TOTAL:
        p=rng.randrange(n)
        if p not in seen: seen.add(p); pos.append(p)
    pos.sort(); return pos
def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode('utf-8'), sys.argv[3]
    w=wave.open(inp); params=w.getparams(); frames=w.readframes(w.getnframes()); w.close()
    a=array.array('h'); a.frombytes(frames)
    bits=[(len(secret)>>i)&1 for i in range(32)]
    for b in secret: bits += [(b>>i)&1 for i in range(8)]
    pos = positions(len(a))
    for p,bit in zip(pos,bits):
        a[p]=(a[p]&~1)|bit
    w=wave.open(outp,'wb'); w.setparams(params); w.writeframes(a.tobytes()); w.close()
main()
