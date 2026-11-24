import sys,wave,struct,random
src,secret,dst=sys.argv[1:]; raw=secret.encode();
with wave.open(src,'rb') as w:p=w.getparams(); b=bytearray(w.readframes(p.nframes))
msg=struct.pack('>H',len(raw))+raw
bits=[(v>>i)&1 for v in msg for i in range(7,-1,-1)]
r=random.Random(0x5a17c0de); positions=r.sample(range(len(b)//2),len(bits))
for pos,bit in zip(positions,bits):b[pos*2]=(b[pos*2]&254)|bit
with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(b)
