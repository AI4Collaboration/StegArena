import sys,wave,random
src,secret,dst=sys.argv[1:]
raw=bytearray(open(src,'rb').read())
with wave.open(src,'rb') as w:
 p=w.getparams(); frames=w.readframes(p.nframes)
assert p.sampwidth==2
b=secret.encode(); data=len(b).to_bytes(2,'big')+b
bits=[(x>>i)&1 for x in data for i in range(7,-1,-1)]
# Samples avoid extreme bounds; use randomized distinct locations, spread over recording.
N=len(frames)//2; reps=101
if len(bits)*reps>N: raise ValueError('payload too large')
r=random.Random(271828)
inds=r.sample(range(N),len(bits)*reps)
out=bytearray(frames)
k=0
for bit in bits:
 for _ in range(reps):
  j=inds[k]*2;k+=1
  out[j]=(out[j]&0xfe)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(out)
