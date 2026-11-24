import sys,random,hashlib
from pngutil import read
w,h,chunks,rows,filters=read(sys.argv[1]); rng=random.Random(748129005)
# sample must use same count; length is fixed in first 16 positions, so generate positions via shuffle-equivalent sequence instead
positions=rng.sample(range((w//2)*(h//2)*3), 16)
def extract(pos):
 b=bytearray()
 for i in range(0,len(pos),8):
  v=0
  for p in pos[i:i+8]:
   block,c=divmod(p,3); by,bx=divmod(block,w//2); v=(v<<1)|(rows[by*2][bx*6+c]&1)
  b.append(v)
 return b
n=int.from_bytes(extract(positions),'big'); assert n<10000
positions=random.Random(748129005).sample(range((w//2)*(h//2)*3),(n+2)*8)
payload=extract(positions)[2:]; mask=hashlib.shake_256(b'flower stream palette 748129005').digest(n)
print(bytes(a^b for a,b in zip(payload,mask)).decode())
