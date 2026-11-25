import sys,wave,struct,random,zlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); a=bytearray(w.readframes(w.getnframes()))
if p.sampwidth!=2: raise ValueError('expected 16-bit PCM')
b=zlib.compress(secret.encode()); data=struct.pack('>H',len(b))+b
r=random.Random(951328); used=set()
for i in range(len(data)*8):
 while True:
  pos=len(a)//2-100000+r.randrange(12000)
  if pos not in used: used.add(pos);break
 bit=((data[i//8]>>(7-i%8))&1)^r.getrandbits(1)
 a[2*pos]=(a[2*pos]&254)|bit
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(a)
