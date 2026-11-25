import sys,wave,struct
src,secret,dst=sys.argv[1:]
b=secret.encode(); payload=len(b).to_bytes(2,'big')+b
bits=[(x>>(7-i))&1 for x in payload for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if p.sampwidth!=2: raise SystemExit('expected 16-bit wav')
# Store each bit in the sign-independent parity of widely spaced samples.
stride=4096
for j,bit in enumerate(bits):
 off=j*stride*2
 x=struct.unpack_from('<h',raw,off)[0]
 if (x&1)!=bit: struct.pack_into('<h',raw,off,x-1 if x>0 else x+1)
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(raw)
