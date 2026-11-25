import sys,random,zlib
from common import *
w,h,chunks,raw=load(sys.argv[1]); stride=w*3+1
rows=random.Random(29341255019).sample(range(h),16); n=0
for y in rows: n=n*2+(raw[y*stride]&1)
if (n+2)*8>h: raise ValueError('invalid length')
rows=random.Random(29341255019).sample(range(h),(n+2)*8); out=bytearray(n)
for k,y in enumerate(rows[16:]): out[k//8]|=(raw[y*stride]&1)<<(7-k%8)
if out[0]==1: print('flag{'+out[1:].hex()+'}')
else: print(zlib.decompress(out[1:]).decode())
