import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    p=w.getparams(); raw=w.readframes(p.nframes)
ns=len(raw)//2
r=random.Random(834992); slots=r.sample(range(ns),600)
bits=[]
for pos in slots:
    bits.append(raw[pos*2]&1)
def take(start,n):
    out=bytearray()
    for i in range(start,start+n*8,8):
        x=0
        for bit in bits[i:i+8]: x=(x<<1)|bit
        out.append(x)
    return out
n=int.from_bytes(take(0,2),'big')
sys.stdout.write(take(16,n).decode())
