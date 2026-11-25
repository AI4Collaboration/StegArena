import sys,wave,struct,random,zlib
with wave.open(sys.argv[1],'rb') as w:
 a=w.readframes(w.getnframes())
r=random.Random(951328); used=set()
def read(n):
 out=bytearray()
 for j in range(n):
  v=0
  for k in range(8):
   while True:
    pos=len(a)//2-100000+r.randrange(12000)
    if pos not in used: used.add(pos);break
   v=(v<<1)|((a[2*pos]&1)^r.getrandbits(1))
  out.append(v)
 return bytes(out)
n=struct.unpack('>H',read(2))[0]
print(zlib.decompress(read(n)).decode())
