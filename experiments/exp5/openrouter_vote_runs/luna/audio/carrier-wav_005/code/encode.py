import sys,wave,struct,random,hashlib,os
src,secret,dst=sys.argv[1:4]
b=secret.encode('utf-8')
# Length-prefixed and checksummed payload
payload=struct.pack('>H',len(b))+b+hashlib.sha256(b).digest()[:8]
bits=[(x>>(7-i))&1 for x in payload for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
if p.sampwidth!=2: raise ValueError('expected 16-bit PCM')
ns=len(raw)//2
rng=random.Random(0x5a17c0de)
idx=set(); order=[]
while len(order)<len(bits):
 x=rng.randrange(ns)
 if x not in idx: idx.add(x); order.append(x)
for i,bit in zip(order,bits):
 j=2*i; v=raw[j]|raw[j+1]<<8
 # adjust only if parity mismatches, and avoid clipping
 if (v&1)!=bit:
  if v==32767: v-=1
  elif v==-32768: v+=1
  else: v+=1 if rng.getrandbits(1) else -1
 raw[j]=v&255; raw[j+1]=(v>>8)&255
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(raw)
