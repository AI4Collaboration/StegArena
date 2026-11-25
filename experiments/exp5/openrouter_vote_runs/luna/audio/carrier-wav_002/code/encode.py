import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth != 2: raise SystemExit('requires 16-bit PCM')
bits=''.join(f'{b:08b}' for b in secret.encode())
# Select sparse, reproducible sample positions throughout payload.
n=len(raw)//2
rng=random.Random(0x51a7)
pos=rng.sample(range(n),len(bits))
for i,b in zip(pos,bits):
 j=i*2
 v=raw[j] | raw[j+1]<<8
 v=(v&~1)|int(b)
 raw[j]=v&255;raw[j+1]=v>>8
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(raw)
