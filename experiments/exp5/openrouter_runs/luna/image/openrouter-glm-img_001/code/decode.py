# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; pix=im.load()
r=random.Random(712081); coords=list(range(w*h)); r.shuffle(coords)
def read(n):
 out=[]
 for idx in coords[:n]:
  x,y=idx%w,idx//w; c=(idx*1103515245+12345)%3; out.append(pix[x,y][c]&1)
 b=bytearray()
 for i in range(0,len(out),8):
  v=0
  for bit in out[i:i+8]: v=(v<<1)|bit
  b.append(v)
 return bytes(b)
n=int.from_bytes(read(16),'big')
s=read(16+8*n)[2:2+n]
print(s.decode(),end='')
