#!/usr/bin/env python3
import sys,wave,struct,random
src,secret,dst=sys.argv[1:4]
data=secret.encode(); payload=len(data).to_bytes(2,'big')+data
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
CHIP=8192; AMP=64
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=w.readframes(w.getnframes())
a=list(struct.unpack('<%dh'%(len(raw)//2),raw)); ch=p.nchannels
assert len(bits)*CHIP<=len(a)//ch
rng=random.Random(0x5A17C9)
for k,bit in enumerate(bits):
 sign=1 if bit else -1; base=k*CHIP
 for j in range(CHIP):
  v=sign*AMP*rng.choice((-1,1))*(1 if j&1 else -1)
  for c in range(ch):
   ix=(base+j)*ch+c; a[ix]=max(-32768,min(32767,a[ix]+v))
out=struct.pack('<%dh'%len(a),*a)
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(out)
