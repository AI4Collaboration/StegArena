import sys,wave,random
src,secret,dst=sys.argv[1:4]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth!=2: raise SystemExit('16-bit PCM required')
b=secret.encode(); bits=[(len(b)>>i)&1 for i in range(32)]+[(x>>i)&1 for x in b for i in range(8)]
# Touch only the carrier samples needed; deterministic pseudorandom placement.
r=random.Random(0x574156); slots=r.sample(range(0,len(raw),2),len(bits))
for pos,bit in zip(slots,bits):
 v=raw[pos]|raw[pos+1]<<8; v=(v&0xfffe)|bit; raw[pos]=v&255; raw[pos+1]=v>>8
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(raw)
