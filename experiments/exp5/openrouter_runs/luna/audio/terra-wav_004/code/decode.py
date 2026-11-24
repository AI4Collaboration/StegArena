import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:b=w.readframes(w.getnframes())
r=random.Random(0x5a17c0de)
def read(n):
 pos=r.sample(range(len(b)//2),n*8);bits=[b[p*2]&1 for p in pos]
 return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
# sample once same sequence used by encoder, length prefix, then payload
pos=r.sample(range(len(b)//2), (2+1024)*8)
def get(n):
 bits=[b[p*2]&1 for p in pos[:n*8]]
 return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
n=struct.unpack('>H',get(2))[0];print(get(n+2)[2:].decode())
