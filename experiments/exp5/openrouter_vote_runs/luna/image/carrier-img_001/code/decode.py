import sys,random
from PIL import Image
px=list(Image.open(sys.argv[1]).convert('RGB').getdata()); ix=list(range(len(px)));random.Random(0x53414b555241).shuffle(ix)
def rd(start,n):
 a=bytearray()
 for j in range(start,start+n,8):
  b=0
  for p in ix[j:j+8]:b=b*2+(px[p][2]&1)
  a.append(b)
 return bytes(a)
n=int.from_bytes(rd(0,32),'big');sys.stdout.write(rd(32,n*8).decode())
