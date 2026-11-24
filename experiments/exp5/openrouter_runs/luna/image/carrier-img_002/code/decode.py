import sys, random, hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; pix=im.load()
coords=[(x,y,c) for y in range(h) for x in range(w) for c in range(3)]
random.Random(7654321).shuffle(coords)
def readbits(start,count):
 out=bytearray()
 for i in range(start,start+count,8):
  v=0
  for x,y,c in coords[i:min(i+8,start+count)]: v=(v<<1)|(pix[x,y][c]&1)
  out.append(v)
 return bytes(out)
n=int.from_bytes(readbits(0,16),'big'); enc=readbits(16,n*8)
key=b'landscape-v1'; stream=b''; i=0
while len(stream)<n:
 stream+=hashlib.sha256(key+i.to_bytes(4,'big')).digest(); i+=1
print(bytes(a^b for a,b in zip(enc,stream)).decode(),end='')
