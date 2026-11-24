import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;p=im.load()
import math
N=w*h*3; start=1234567%N; step=104729
while math.gcd(step,N)!=1: step+=2
def pos(i):return (start+i*step)%N
def extract(pos):
 i,c=divmod(pos,3);return p[i%w,i//w][c]&1
n=0
for i in range(32):n=(n<<1)|extract(pos(i))
if n>1000000:raise SystemExit('invalid')
bits=[extract(pos(i)) for i in range(32,32+n*8)]
out=bytes(sum(bits[j+k]<<(7-k) for k in range(8)) for j in range(0,len(bits),8))
print(out.decode(),end='')
