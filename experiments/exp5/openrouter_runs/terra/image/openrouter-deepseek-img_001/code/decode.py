import sys,random
from pngutil import read
_,w,h,p,_=read(sys.argv[1]); r=random.Random(79653943)
# sample must use the same sample length; generate fixed positions via shuffle instead
positions=[]
def getbyte():
 val=0
 for _ in range(8):
  pos=r.randrange(len(p))
  while pos in positions: pos=r.randrange(len(p))
  positions.append(pos); val=(val<<1)|(p[pos]&1)
 return val
n=(getbyte()<<8)|getbyte()
print(bytes(getbyte() for _ in range(n)).decode())
