import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
payload=secret.encode()
blob=b'WV1'+struct.pack('>H',len(payload))+payload
bits=[(b>>i)&1 for b in blob for i in range(8)]
with wave.open(src,'rb') as w:
 params=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if params.sampwidth!=2: raise ValueError('requires 16-bit PCM')
n=len(raw)//2
if len(bits)>n: raise ValueError('too long')
r=random.Random(0x57415631)
for pos,bit in zip(r.sample(range(n),len(bits)),bits):
 off=pos*2
 v=raw[off]|raw[off+1]<<8
 v=(v&0xfffe)|bit
 raw[off]=v&255;raw[off+1]=v>>8
with wave.open(dst,'wb') as w:
 w.setparams(params);w.writeframes(raw)
