import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA'); w,h=im.size
# deterministic matching permutation
import random
p=list(range(w*h));random.Random(0x51A7E).shuffle(p)
a=im.getchannel('A').tobytes()
def byte(i):
 v=0
 for j in range(i,i+8):v=(v<<1)|(a[p[j]]&1)
 return v
n=(byte(0)<<8)|byte(8)
print(bytes(byte(16+i*8) for i in range(n)).decode(),end='')
