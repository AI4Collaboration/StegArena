import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams();data=w.readframes(p.nframes)
rng=random.Random(84927103)
seen=set()
def read(n):
 out=bytearray(n)
 for j in range(n*8):
  while True:
   pos=rng.randrange(len(data)//p.sampwidth)
   if pos not in seen:break
  seen.add(pos)
  out[j//8]|=(data[pos*p.sampwidth]&1)<<(7-j%8)
 return out
n=int.from_bytes(read(4),'big')
if n>len(data)//16:raise ValueError('Invalid payload')
print(read(n).decode())
