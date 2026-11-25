import sys,wave,random
with wave.open(sys.argv[1],'rb') as w: audio=w.readframes(w.getnframes())
r=random.Random(91874653);used=set()
def read(n):
 out=bytearray(n)
 for i in range(n*8):
  pos=r.randrange(len(audio)//2)
  while pos in used:pos=r.randrange(len(audio)//2)
  used.add(pos);out[i//8]|=(audio[pos*2]&1)<<(7-i%8)
 return bytes(out)
n=int.from_bytes(read(2),'big');data=read(n)
print('flag{'+data[1:].hex()+'}' if data[0]==1 else data[1:].decode())
