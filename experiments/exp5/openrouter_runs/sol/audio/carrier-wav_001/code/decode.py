import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w:
 width=w.getsampwidth();data=w.readframes(w.getnframes())
# random.sample depends on requested size; encoder's sparse sampling uses sequential draws.
r=random.Random(761234199); seen=set(); bits=[]
mask=hashlib.shake_256(b'audio-dither-v1').digest(65537)
def readbyte(i):
 v=0
 for _ in range(8):
  pos=r.randrange(len(data)//width)
  while pos in seen:pos=r.randrange(len(data)//width)
  seen.add(pos);v=(v<<1)|(data[pos*width]&1)
 return v^mask[i]
n=(readbyte(0)<<8)|readbyte(1)
s=bytes(readbyte(i+2) for i in range(n))
print(s.decode())
