#!/usr/bin/env python3
import sys,wave,array,random
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw)
if sys.byteorder!='little': a.byteswap()
N=8192; start=88200; rng=random.Random(0x6d697374)
def bit(k):
    pn=[1 if rng.getrandbits(1) else -1 for _ in range(N)]; off=start+k*N
    return sum(a[off+j]*p for j,p in enumerate(pn))>0
def get(n):
    out=[]
    for i in range(n):
        v=0
        for j in range(8): v=(v<<1)|bit(i*8+j)
        out.append(v)
    return bytes(out)
n=int.from_bytes(get(2),'big'); sys.stdout.write(get(n+2)[2:].decode())
