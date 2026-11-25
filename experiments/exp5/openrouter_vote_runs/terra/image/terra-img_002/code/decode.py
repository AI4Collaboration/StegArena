import sys,random,hashlib,zlib
from pngutil import load
_,pix,_=load(sys.argv[1]);rng=random.Random(9523478901);idx=rng.sample(range(len(pix)),16);mask=hashlib.shake_256(b'image texture encoding').digest(2)
def get(indices):
 out=bytearray()
 for j in range(0,len(indices),8):
  v=0
  for i in indices[j:j+8]:v=(v<<1)|(pix[i]&1)
  out.append(v)
 return out
n=int.from_bytes(bytes(a^b for a,b in zip(get(idx),mask)),'big');idx=random.Random(9523478901).sample(range(len(pix)),(n+2)*8);mask=hashlib.shake_256(b'image texture encoding').digest(n+2);data=bytes(a^b for a,b in zip(get(idx),mask))[2:]
print('flag{'+data[1:].hex()+'}' if data[0]==70 else zlib.decompress(data[1:]).decode())
