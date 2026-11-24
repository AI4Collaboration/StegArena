import sys,wave,struct
src,secret,dst=sys.argv[1:]; b=secret.encode(); payload=len(b).to_bytes(4,'big')+b
bits=[(x>>i)&1 for x in payload for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes)); n=len(raw)//2
 if p.sampwidth!=2 or len(bits)>n: raise ValueError()
 for j,bit in enumerate(bits):
  off=2*((j*n)//len(bits)); v=struct.unpack_from('<h',raw,off)[0]
  if v&1 != bit: struct.pack_into('<h',raw,off,v^1)
 with wave.open(dst,'wb') as o: o.setparams(p); o.writeframes(raw)
