import sys,wave,struct,random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth!=2: raise ValueError('requires 16-bit PCM')
data=secret.encode(); stream=b'W1'+struct.pack('>H',len(data))+data
bits=[(b>>i)&1 for b in stream for i in range(7,-1,-1)]
# Deterministic keyed pseudorandom sample positions, avoiding sequential LSB payloads.
r=random.Random(0x7a9b31d2)
indices=r.sample(range(len(raw)//2),65536)[:len(bits)]
for i,bit in zip(indices,bits):
 j=i*2; raw[j]=(raw[j]&254)|bit
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(raw)
