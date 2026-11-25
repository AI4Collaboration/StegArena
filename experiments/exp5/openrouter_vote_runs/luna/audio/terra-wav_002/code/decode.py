import sys,wave,random
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
r=random.Random(0x574156); slots=r.sample(range(0,len(raw),2),len(raw)//2 if len(raw)//2 < 1000 else 632)
def bit(i): return ((raw[slots[i]+1]<<8)|raw[slots[i]])&1
n=sum(bit(i)<<i for i in range(32))
if n>100000: raise SystemExit('invalid message')
print(bytes(sum(bit(32+j*8+k)<<k for k in range(8)) for j in range(n)).decode(),end='')
