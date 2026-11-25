#!/usr/bin/env python3
import sys,wave,array,random
src,secret,dst=sys.argv[1:4]; data=secret.encode()+b'\0'; bits=[(b>>i)&1 for b in data for i in range(8)]
with wave.open(src,'rb') as w:p=w.getparams();raw=w.readframes(w.getnframes())
a=array.array('h');a.frombytes(raw);c=p.nchannels;N=16384
for j,bit in enumerate(bits):
 rng=random.Random(918273+j)
 for k in range(N):
  i=(j*N+k)*c; d=20 if rng.getrandbits(1) else -1
  if not bit:d=-d
  a[i]=max(-32768,min(32767,a[i]+d));a[i+c]=max(-32768,min(32767,a[i+c]-d))
with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(a.tobytes())
