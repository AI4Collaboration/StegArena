import sys
from common import load,positions
w,h,chunks,filters,pixels=load(sys.argv[1]); inds=positions(len(pixels),32)
n=0
for i in inds: n=(n<<1)|(pixels[i]&1)
if n>100000: raise ValueError('invalid length')
inds=positions(len(pixels),(n+4)*8); data=bytearray()
for j in range(32,len(inds),8):
 v=0
 for i in inds[j:j+8]: v=(v<<1)|(pixels[i]&1)
 data.append(v)
print(data.decode())
