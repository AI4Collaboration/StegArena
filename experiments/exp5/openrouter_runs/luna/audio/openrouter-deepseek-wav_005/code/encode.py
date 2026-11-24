import sys, wave, random
src, secret, dst=sys.argv[1:]
data=secret.encode()
bits=[]
for b in len(data).to_bytes(2,'big')+data:
    bits.extend((b >> i)&1 for i in range(7,-1,-1))
with wave.open(src,'rb') as w:
    p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth != 2: raise ValueError('16-bit PCM required')
ns=len(raw)//2
r=random.Random(834992)
# Select unique pseudorandom sample slots, with a deterministic permutation.
slots=r.sample(range(ns),len(bits))
for pos,bit in zip(slots,bits):
    off=pos*2
    v=raw[off] | (raw[off+1]<<8)
    v=(v & 0xfffe)|bit
    raw[off]=v&255; raw[off+1]=v>>8
with wave.open(dst,'wb') as w:
    w.setparams(p); w.writeframes(raw)
