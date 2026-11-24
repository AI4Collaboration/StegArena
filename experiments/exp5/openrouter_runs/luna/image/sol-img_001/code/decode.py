import sys,random,struct,zlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;p=im.load();inds=list(range(w*h));random.Random(98432).shuffle(inds)
def gb(i):
 c=random.Random(0x7291+i).choices((-1,1),k=192);s=0
 for k,v in enumerate(c):
  idx=inds[i*192+k];s+=v*p[idx%w,idx//w][2]
 return int(s>0)
def byte(i):
 v=0
 for j in range(8):v=(v<<1)|gb(i*8+j)
 return v
n=struct.unpack('>I',bytes(byte(i) for i in range(4)))[0]
if n>10000:raise ValueError('invalid')
d=bytes(byte(i+4) for i in range(n));crc=struct.unpack('>I',bytes(byte(i+4+n) for i in range(4)))[0]
if crc!=zlib.crc32(d):raise ValueError('corrupt')
print(d.decode(),end='')
