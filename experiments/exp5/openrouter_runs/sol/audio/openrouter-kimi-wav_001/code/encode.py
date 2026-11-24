import sys,wave,random,struct,zlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=secret.encode(); payload=struct.pack('>H',len(payload))+payload
rng=random.Random(73041982)
positions=rng.sample(range(len(data)//p.sampwidth),4096)
for j,i in enumerate(positions[:len(payload)*8]):
 k=i*p.sampwidth
 data[k]=(data[k]&254)|((payload[j//8]>>(7-j%8))&1)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
