#!/usr/bin/env python3
import sys,wave,array,random
inp,secret,out=sys.argv[1:4]; b=secret.encode(); payload=len(b).to_bytes(2,'big')+b
bits=[(x>>(7-i))&1 for x in payload for i in range(8)]
with wave.open(inp,'rb') as w: params=w.getparams(); raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw)
if sys.byteorder!='little': a.byteswap()
N=8192; start=88200; rng=random.Random(0x6d697374)
for k,bit in enumerate(bits):
    pn=[1 if rng.getrandbits(1) else -1 for _ in range(N)]; off=start+k*N
    for j,p in enumerate(pn):
        i=off+j; a[i]=p*(1 if bit else -1)*16384
if sys.byteorder!='little': a.byteswap()
with wave.open(out,'wb') as w: w.setparams(params); w.writeframes(a.tobytes())
