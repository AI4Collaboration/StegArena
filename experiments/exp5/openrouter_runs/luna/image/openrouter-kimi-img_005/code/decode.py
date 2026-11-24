import sys,hashlib,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;px=im.load();inds=list(range(w*h*3));random.Random(0xA73D9021).shuffle(inds)
def rd(pos,n):
 out=bytearray()
 for i in range(pos,pos+n,8):
  v=0
  for j in inds[i:i+8]:p=j//3;v=v<<1|(px[p%w,p//w][j%3]&1)
  out.append(v)
 return bytes(out)
salt=rd(0,128);n=int.from_bytes(rd(128,16),'big');enc=rd(144,n*8);stream=b'';i=0
while len(stream)<n:stream+=hashlib.sha256(salt+i.to_bytes(4,'big')).digest();i+=1
print(bytes(a^b for a,b in zip(enc,stream)).decode())
