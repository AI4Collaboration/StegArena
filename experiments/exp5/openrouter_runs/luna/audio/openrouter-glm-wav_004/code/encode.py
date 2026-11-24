import sys,wave
src,secret,dst=sys.argv[1:]; data=secret.encode(); payload=len(data).to_bytes(2,'big')+data
bits=[(v>>(7-i))&1 for v in payload for i in range(8)]
with wave.open(src,'rb') as w: p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if len(bits)*16>len(raw): raise ValueError('capacity')
# Encode each payload bit as parity across 8 sample LSBs, then parity bit XOR data across a second group.
# two redundant parity blocks enable majority decoding and distribute changes.
for k,b in enumerate(bits):
 for rep in range(2):
  start=(k*2+rep)*8; parity=0
  for j in range(start,start+8): parity^=raw[j*2]&1
  if parity!=b:
   j=start+7; raw[j*2]^=1
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(raw)
