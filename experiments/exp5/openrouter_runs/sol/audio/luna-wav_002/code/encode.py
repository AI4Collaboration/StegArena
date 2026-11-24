import sys,wave,random,hashlib,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); audio=bytearray(w.readframes(p.nframes))
data=secret.encode(); payload=struct.pack('>H',len(data))+data+hashlib.sha256(data).digest()[:8]
r=random.Random(8349051783)
positions=r.sample(range(len(audio)//p.sampwidth),len(payload)*8)
mask=random.Random(281098435)
for i,pos in enumerate(positions):
 bit=((payload[i//8]>>(7-i%8))&1)^mask.getrandbits(1)
 offset=pos*p.sampwidth
 audio[offset]=(audio[offset]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(audio)
