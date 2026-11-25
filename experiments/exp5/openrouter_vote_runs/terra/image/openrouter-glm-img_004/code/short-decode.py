import sys,zlib
from common import *
w,h,chunks,raw=load(sys.argv[1]); stride=w*3; rows=[]; prev=bytearray(stride)
for y in range(h):
 off=y*(stride+1); prev=unfilter(raw[off+1:off+1+stride],prev,raw[off]); rows.append(prev)
def read(n):
 idx=positions(w,h,n*2*15); out=bytearray(n)
 for k in range(n*2):
  val=0
  for j,p in enumerate(idx[k*15:k*15+15],1):
   if rows[p//stride][p%stride]&1: val^=j
  out[k//2]|=val<<(4 if k%2==0 else 0)
 return out
size=int.from_bytes(read(2),'big'); out=read(size+2)[2:]
if out[0]==1: print('flag{'+out[1:].hex()+'}')
else: print(zlib.decompress(out[1:]).decode())
