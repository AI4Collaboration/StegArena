import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
b=secret.encode()
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
assert p.sampwidth==2
n=len(raw)//2
# payload bytes stored once, dispersed at deterministic positions
bits=[(x>>i)&1 for x in b for i in range(8)]
r=random.Random(781923)
inds=r.sample(range(n),len(bits))
for idx,bit in zip(inds,bits):
 off=idx*2; v=struct.unpack_from('<h',raw,off)[0]
 struct.pack_into('<h',raw,off,(v&~2)|(bit<<1))
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(raw)
