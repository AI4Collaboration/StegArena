import sys,wave,random,struct,zlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
b=secret.encode(); payload=struct.pack('>H',len(b))+b+struct.pack('>I',zlib.crc32(b))
r=random.Random(45988323)
positions=r.sample(range(len(data)//p.sampwidth),len(payload)*8)
for j,pos in enumerate(positions):
 i=pos*p.sampwidth
 data[i]=(data[i]&254)|((payload[j//8]>>(7-j%8))&1)
with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(data)
