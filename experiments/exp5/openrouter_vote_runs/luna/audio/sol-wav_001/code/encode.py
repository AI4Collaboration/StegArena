import sys,wave,random
src, secret, dst=sys.argv[1:]
bits=''.join(f'{b:08b}' for b in secret.encode())
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if p.sampwidth != 2: raise SystemExit('expected 16-bit PCM')
# Uniformly distribute a short payload across the carrier.
r=random.Random(0x5a17c0de)
idx=sorted(r.sample(range(len(raw)//2),len(bits)))
for i,b in zip(idx,bits):
 j=i*2; v=int.from_bytes(raw[j:j+2],'little',signed=True)
 v=(v & ~1)|int(b)
 raw[j:j+2]=v.to_bytes(2,'little',signed=True)
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(raw)
