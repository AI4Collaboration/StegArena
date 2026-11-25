import sys,wave,struct,random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=w.readframes(p.nframes)
if p.sampwidth!=2: raise SystemExit('16-bit wav required')
x=list(struct.unpack('<%dh'%(len(raw)//2),raw)); data=secret.encode(); payload=len(data).to_bytes(2,'big')+data
bits=[(v>>(7-k))&1 for v in payload for k in range(8)]; N=20000
if len(bits)*N>p.nframes: raise SystemExit('too short')
for j,bit in enumerate(bits):
 for i in range(N):
  for c in range(p.nchannels):
   q=(j*N+i)*p.nchannels+c; x[q]=(x[q]&~1)|bit
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(struct.pack('<%dh'%len(x),*x))
