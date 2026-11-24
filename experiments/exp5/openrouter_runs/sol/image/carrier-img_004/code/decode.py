import sys
from common import *
c,w,h,p=read(sys.argv[1]); loc=positions(len(p)); out=bytearray()
for i in range(1024):
 v=0
 for j in range(8):v=(v<<1)|(p[loc[i*8+j]]&1)
 out.append(v^mask(1024)[i])
 if i==1:n=int.from_bytes(out,'big')
 if i>=1 and len(out)==n+2:break
print(out[2:].decode())
