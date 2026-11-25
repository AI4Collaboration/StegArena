import sys,wave,struct,random
src,secret,dst=sys.argv[1:]
data=secret.encode()
# framed payload
payload=b'SG1'+len(data).to_bytes(2,'big')+data
bits=[(b>>i)&1 for b in payload for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth != 2: raise ValueError('expected 16 bit')
samples=len(raw)//2
# pseudorandom positions across samples, deterministic; only edit if needed
rng=random.Random(9741)
positions=rng.sample(range(samples),len(bits))
for pos,b in zip(positions,bits):
 v=struct.unpack_from('<h',raw,pos*2)[0]
 struct.pack_into('<h',raw,pos*2,(v&~1)|b)
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(raw)
