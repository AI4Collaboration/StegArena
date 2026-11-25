import sys
from pngutil import read,positions
w,h,rows,_,_=read(sys.argv[1]); inds=positions(w,h,65536) # sample prefix independent of length
bits=[rows[i//(w*3)][i%(w*3)]&1 for i in inds]
n=0
for b in bits[:16]:n=(n<<1)|b
out=bytearray()
for j in range(n):
 v=0
 for b in bits[16+j*8:24+j*8]:v=(v<<1)|b
 out.append(v)
print(out.decode())
