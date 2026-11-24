import sys,wave,struct,random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth!=2 or p.comptype!='NONE': raise SystemExit('requires PCM16')
data=b'WAVMSG01'+len(secret.encode()).to_bytes(2,'big')+secret.encode()
bits=[(b>>i)&1 for b in data for i in range(7,-1,-1)]
# Deterministic spread across sample bytes, use the low bit of each 16-bit sample.
n=len(raw)//2
r=random.Random(0x51A7E)
inds=r.sample(range(n),len(bits))
for ix,bit in zip(inds,bits):
 j=ix*2
 x=int.from_bytes(raw[j:j+2],'little',signed=True)
 raw[j:j+2]=((x&~1)|bit).to_bytes(2,'little',signed=True)
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(raw)
