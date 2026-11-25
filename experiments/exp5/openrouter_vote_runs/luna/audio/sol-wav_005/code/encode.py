import sys,wave,random
src,key,dst=sys.argv[1:]
data=key.encode(); bits=[(b>>i)&1 for b in data for i in range(8)]
with wave.open(src,'rb') as f:
 p=f.getparams(); raw=bytearray(f.readframes(p.nframes))
# Spread sparse modifications evenly through the recording.
n=len(raw)//2; rng=random.Random(628014); positions=sorted(rng.sample(range(n),len(bits)))
for j,b in zip(positions,bits):
 k=j*2; v=int.from_bytes(raw[k:k+2],'little',signed=True); raw[k:k+2]=((v&~1)|b).to_bytes(2,'little',signed=True)
with wave.open(dst,'wb') as f:f.setparams(p);f.writeframes(raw)
