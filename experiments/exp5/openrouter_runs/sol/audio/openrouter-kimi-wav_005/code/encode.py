import sys,wave,random,struct,zlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=secret.encode(); payload=struct.pack('>H',len(payload))+payload
rng=random.Random(624198231)
positions=rng.sample(range(len(data)//p.sampwidth),8192)
for i,pos in enumerate(positions[:len(payload)*8]):
 bit=((payload[i//8]>>(i%8))&1)^rng.getrandbits(1)
 off=pos*p.sampwidth
 data[off]=(data[off]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
