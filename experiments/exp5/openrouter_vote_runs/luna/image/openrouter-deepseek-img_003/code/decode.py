import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; pix=im.load()
pos=list(range(w*h*3)); random.Random(0x51A7E).shuffle(pos)
def readbit(i):
 s=0
 for n in pos[i*5:(i+1)*5]:
  p,c=divmod(n,3); s^=pix[p%w,p//w][c]&1
 return s
head=bytes(sum(readbit(i*8+j)<<(7-j) for j in range(8)) for i in range(2))
n=int.from_bytes(head,'big')
data=bytes(sum(readbit(i*8+j)<<(7-j) for j in range(8)) for i in range(2,n+2))
raw=bytes(a^b for a,b in zip(data,hashlib.shake_256(b'landscape-waterfall-v1').digest(n)))
check=bytes(sum(readbit(i*8+j)<<(7-j) for j in range(8)) for i in range(n+2,n+6))
if hashlib.sha256(raw).digest()[:4]!=check: raise SystemExit('invalid message')
print(raw.decode())
