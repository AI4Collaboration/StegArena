import sys, random, struct
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
raw=im.tobytes(); rng=random.Random(0x6f13a9)
pos=list(range(len(raw))); rng.shuffle(pos)
def read(start,n):
 out=bytearray()
 for j in range(n):
  b=0
  for p in pos[(start+j)*8:(start+j+1)*8]: b=(b<<1)|(raw[p]&1)
  out.append(b)
 return bytes(out)
n=struct.unpack('>I',read(0,4))[0]
print(read(4,n).decode('utf-8'),end='')
