import sys,wave,random,hashlib,struct
src,secret,out=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
b=secret.encode(); payload=struct.pack('>H',len(b))+b
mask=hashlib.shake_256(b'audio-dither-v1').digest(len(payload)); payload=bytes(a^b for a,b in zip(payload,mask))
r=random.Random(761234199)
positions=r.sample(range(len(data)//p.sampwidth),len(payload)*8)
for i,pos in enumerate(positions):
 j=pos*p.sampwidth; data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(out,'wb') as w:
 w.setparams(p);w.writeframes(data)
