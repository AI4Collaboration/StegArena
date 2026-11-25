#!/usr/bin/env python3
import sys
sys.path.insert(0,'/workspace/code')
from encode import readpng,positions
w,h,bpp,data=readpng(sys.argv[1]); pos=positions(w,h,bpp,data,32)
n=sum((data[p]&1)<<(31-i) for i,p in enumerate(pos))
pos=positions(w,h,bpp,data,32+n*8)[32:]
payload=bytes(sum((data[p]&1)<<(7-i) for i,p in enumerate(pos[j:j+8])) for j in range(0,n*8,8))
sys.stdout.write(payload.decode())
