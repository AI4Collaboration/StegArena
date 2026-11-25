#!/usr/bin/env python3
import sys,wave,array,random
with wave.open(sys.argv[1],'rb') as w:p=w.getparams();raw=w.readframes(w.getnframes())
a=array.array('h');a.frombytes(raw);c=p.nchannels;N=16384;out=bytearray();val=0
for j in range(len(a)//c//N):
 rng=random.Random(918273+j);score=0
 for k in range(N):
  i=(j*N+k)*c;pn=1 if rng.getrandbits(1) else -1;score+=(a[i]-a[i+c])*pn
 val|=int(score>0)<<(j&7)
 if j&7==7:
  if val==0:break
  out.append(val);val=0
print(out.decode())
