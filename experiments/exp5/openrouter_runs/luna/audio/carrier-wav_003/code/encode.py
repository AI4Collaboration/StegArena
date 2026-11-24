import sys,wave,hashlib
src,secret,dst=sys.argv[1:]
b=secret.encode(); payload=len(b).to_bytes(2,'big')+b
bits=[(x>>(7-i))&1 for x in payload for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
# sparse fixed positions in sample's least significant byte; each selected far apart
 samples=len(raw)//p.sampwidth
 seed=hashlib.sha256(b'audio-secret').digest()
 # deterministic pseudorandom unique positions, indices within samples
 used=set(); positions=[]
 counter=0
 while len(positions)<len(bits):
  h=hashlib.sha256(seed+counter.to_bytes(8,'big')).digest();counter+=1
  x=int.from_bytes(h[:8],'big')%samples
  if x not in used: used.add(x);positions.append(x)
 for x,bit in zip(positions,bits):
  i=x*p.sampwidth
  raw[i]=(raw[i]&0xfe)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(raw)
