import sys,wave,struct,random
with wave.open(sys.argv[1],'rb') as w:
 raw=w.readframes(w.getnframes())
r=random.Random(0x7a9b31d2)
indices=r.sample(range(len(raw)//2),65536)
def get(k):
 bits=[raw[2*indices[i]]&1 for i in range(k*8,(k+1)*8)]
 return sum(b<<(7-i) for i,b in enumerate(bits))
h=bytes(get(i) for i in range(2))
if h!=b'W1': raise ValueError('message absent')
n=(get(2)<<8)|get(3)
print(bytes(get(4+i) for i in range(n)).decode())
