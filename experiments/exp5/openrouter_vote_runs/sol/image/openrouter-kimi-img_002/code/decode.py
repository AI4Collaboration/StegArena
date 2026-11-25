import sys,random
from PIL import Image
d=Image.open(sys.argv[1]).convert('RGB').tobytes();pos=random.Random(719083).sample(range(len(d)),8192)
def byte(i):
 v=0
 for p in pos[i*8:i*8+8]:v=v*2+(d[p]&1)
 return v
n=byte(0)*256+byte(1)
print(bytes(byte(i) for i in range(2,n+2)).decode())
