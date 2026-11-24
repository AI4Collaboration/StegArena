#!/usr/bin/env python3
import sys,wave,struct,random
CHIP=8192
with wave.open(sys.argv[1],'rb') as w:
 ch=w.getnchannels(); raw=w.readframes(w.getnframes())
a=struct.unpack('<%dh'%(len(raw)//2),raw)
rng=random.Random(0x5A17C9); vals=[]
for k in range((len(a)//ch)//CHIP):
 s=0; base=k*CHIP
 for j in range(CHIP):
  pn=rng.choice((-1,1))*(1 if j&1 else -1)
  s+=pn*sum(a[(base+j)*ch+c]-a[(base+j-1)*ch+c] for c in range(ch))
 vals.append(1 if s>0 else 0)
def byteat(n): return sum(vals[n+i]<<(7-i) for i in range(8))
n=(byteat(0)<<8)|byteat(8)
sys.stdout.write(bytes(byteat(16+8*i) for i in range(n)).decode())
