import sys,wave,random,hashlib,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
raw=secret.encode(); payload=struct.pack('<I',len(raw))+raw
mask=hashlib.shake_256(b'wave-dither-v1').digest(len(payload))
payload=bytes(a^b for a,b in zip(payload,mask))
r=random.Random(491728637)
indices=r.sample(range(len(data)//p.sampwidth),8192)
assert len(payload)*8<=len(indices)
for j in range(len(payload)*8):
 i=indices[j]*p.sampwidth
 data[i]=(data[i]&254)|((payload[j//8]>>(j%8))&1)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
