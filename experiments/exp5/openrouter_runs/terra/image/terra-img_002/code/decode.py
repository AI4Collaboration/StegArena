import sys,random
from pngutil import read,positions
w,h,p,fs,ch=read(sys.argv[1]); pos=positions(len(p),16); n=0
for i in pos: n=(n<<1)|(p[i]&1)
pos=positions(len(p),(n+2)*8); out=bytearray()
for j in range(16,len(pos),8):
 b=0
 for i in pos[j:j+8]: b=(b<<1)|(p[i]&1)
 out.append(b)
rng=random.Random(718324)
print(bytes(x ^ rng.randrange(256) for x in out).decode())
