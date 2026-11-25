import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 width=w.getsampwidth(); data=w.readframes(w.getnframes())
r=random.Random(593922); seen=set()
def read(n):
 out=bytearray(n)
 for i in range(n*8):
  while True:
   k=r.randrange(len(data)//width)
   if k not in seen: break
  seen.add(k)
  out[i//8]|=((data[k*width])&1)<<(7-i%8)
 return out
n=int.from_bytes(read(4),'big')
if n>100000: raise ValueError('Invalid payload')
print('flag{'+read(n).hex()+'}')
