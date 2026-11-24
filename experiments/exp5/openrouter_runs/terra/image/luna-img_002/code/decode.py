import sys,random
from pngutil import load
w,h,p=load(sys.argv[1]); rng=random.Random(91740142); used=set(range(600))
def getbyte():
 v=0
 for _ in range(8):
  pos=rng.randrange(len(p))
  while pos in used: pos=rng.randrange(len(p))
  used.add(pos); v=(v<<1)|(p[pos]&1)
 return v
n=(getbyte()<<8)|getbyte(); print(bytes(getbyte() for _ in range(n)).decode())
