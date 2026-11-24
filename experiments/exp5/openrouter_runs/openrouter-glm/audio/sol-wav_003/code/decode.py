import sys, wave, random

def positions(n, rnd):
    seen=set()
    while True:
        p=rnd.randrange(0,n)
        if p not in seen:
            seen.add(p); yield p

def main(f):
    with wave.open(f,'rb') as w:
        data=w.readframes(w.getnframes())
    n=len(data)//2
    rnd=random.Random(20241124)
    gen=positions(n,rnd)
    def readbit():
        p0=next(gen); off=p0*2
        return (data[off]|(data[off+1]<<8))&1
    assert readbit()==1
    ln=0
    for _ in range(32): ln=(ln<<1)|readbit()
    out=bytearray()
    for _ in range(ln):
        b=0
        for _ in range(8): b=(b<<1)|readbit()
        out.append(b)
    print(out.decode('utf-8'))

main(sys.argv[1])
