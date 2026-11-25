import sys,wave,random
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
r=random.Random(219831731); used=set()
def nextpos():
 while True:
  k=r.randrange(len(data)//2); j=2*k
  x=int.from_bytes(data[j:j+2],'little',signed=True)
  if k not in used and (x >= 4096 or x < -4096):
   used.add(k); return j
def readbyte():
 v=0
 for _ in range(8): v=(v<<1)|(data[nextpos()]&1)
 return v
n=int.from_bytes(bytes(readbyte() for _ in range(4)),'big')
if n>(len(data)//2//8)-4: raise ValueError('invalid message')
print(bytes(readbyte() for _ in range(n)).decode())
