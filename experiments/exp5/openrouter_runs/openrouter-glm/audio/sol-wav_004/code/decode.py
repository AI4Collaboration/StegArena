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
    w=wave.open(sys.argv[1]); frames=w.readframes(w.getnframes()); w.close()
    a=array.array('h'); a.frombytes(frames)
    pos = positions(len(a))
    stream=[a[p]&1 for p in pos]
    length=0
    for i in range(32): length |= stream[i]<<i
    data=bytearray()
    for i in range(length):
        b=0
        for j in range(8): b |= stream[32+8*i+j]<<j
        data.append(b)
    print(data.decode('utf-8'))
main()
