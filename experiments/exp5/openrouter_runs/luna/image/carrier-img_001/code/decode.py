# /// script
# dependencies = ["pillow"]
# ///
import sys, random, hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size
coords=[(x,y) for y in range(h) for x in range(w)]
random.Random('image-message-v1').shuffle(coords); p=im.load()
def take(n):
 z=0
 for x,y in coords[:n]: z=(z<<1)|(p[x,y][2]&1)
 return z
size=take(16); n=16+size*8+32
bits=[]
for x,y in coords[:n]: bits.append(p[x,y][2]&1)
def pack(bs):
 out=bytearray()
 for i in range(0,len(bs),8):
  v=0
  for b in bs[i:i+8]:v=(v<<1)|b
  out.append(v)
 return bytes(out)
data=pack(bits); msg=data[2:2+size]
if int.from_bytes(data[:2],'big')!=size or data[-4:]!=hashlib.sha256(msg).digest()[:4]: raise SystemExit('invalid message')
print(msg.decode('utf-8'),end='')
