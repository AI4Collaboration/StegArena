import sys,random,struct,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); flat=[v for px in im.getdata() for v in px];idx=list(range(len(flat)));random.Random(928374).shuffle(idx)
def read(k):
 o=bytearray()
 for j in range(0,k,8):
  v=0
  for i in idx[j:j+8]:v=v*2+(flat[i]&1)
  o.append(v)
 return bytes(o)
a=read(32); key=hashlib.sha256(b'landscape watercolor dithering 1947').digest(); length=struct.unpack('>I',bytes(x^key[i%32] for i,x in enumerate(a)))[0]; c=read(32+length*8)[4:]
print(bytes(x^key[(i+4)%32] for i,x in enumerate(c)).decode(),end='')
