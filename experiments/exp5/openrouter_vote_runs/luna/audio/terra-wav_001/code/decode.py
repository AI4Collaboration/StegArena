import sys,wave,random
p=sys.argv[1]
with wave.open(p,'rb') as w:
 params=w.getparams(); raw=w.readframes(w.getnframes())
n=len(raw)//2; idx=list(range(n)); random.Random(87123).shuffle(idx); reps=1
def getbit(bi):
 return int(sum((int.from_bytes(raw[2*j:2*j+2],'little',signed=True)&1) for j in idx[bi*reps:(bi+1)*reps])>reps//2)
def byte(off): return sum(getbit(off+i)<<i for i in range(8))
length=byte(0)*256+byte(8)
print(bytes(byte(16+i*8) for i in range(length)).decode())
