import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); d=im.tobytes();inds=iter(random.Random(97813531).sample(range(len(d)),65536))
def byte():
 v=0
 for _ in range(8):v=(v<<1)|(d[next(inds)]&1)
 return v
n=byte();p=bytes(byte() for _ in range(n));print('flag{'+p[1:].hex()+'}' if p[0]==1 else p[1:].decode())
