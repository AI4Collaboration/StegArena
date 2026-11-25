from PIL import Image
import sys,random,hashlib
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; p=im.load()
r=random.Random(0x51A7); coords=[(x,y) for y in range(h) for x in range(0,w-1,2)]; r.shuffle(coords)
def read(n):
 out=bytearray()
 for j in range(0,n,8):
  v=0
  for x,y in coords[j:j+8]: v=(v<<1)|(((p[x,y][0]&1)^(p[x+1,y][0]&1)))
  out.append(v)
 return bytes(out)
b=read(6)
if b[:4]!=b'STG1': raise ValueError('message not found')
n=int.from_bytes(b[4:6],'big'); d=read((6+n+4)*8)[6:6+n]
if read((6+n+4)*8)[-4:]!=hashlib.sha256(d).digest()[:4]: raise ValueError('corrupt')
print(d.decode())
