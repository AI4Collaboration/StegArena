import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth!=2: raise SystemExit('requires 16-bit PCM')
data=secret.encode(); bits=[(b>>(7-i))&1 for b in struct.pack('>I',len(data))+data for i in range(8)]
# fixed prefix header symbols; spread data bits over audio via seeded sampling.
def put(j,bit):
 a=4*j; b=a+2
 if ((raw[a]&1)^(raw[b]&1))!=bit: raw[b]^=1
for i,bit in enumerate(bits[:32]): put(i,bit)
rest=bits[32:]; pairs=len(raw)//4
rng=random.Random(0x7319); slots=sorted(rng.sample(range(32,pairs),len(rest)))
for j,bit in zip(slots,rest): put(j,bit)
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(raw)
