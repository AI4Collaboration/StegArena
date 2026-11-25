import sys,wave,random,struct,zlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
b=secret.encode(); payload=struct.pack('>H',len(b))+b+struct.pack('>I',zlib.crc32(b))
r=random.Random(91872583); positions=r.sample(range(len(data)//2), 8192)
for i in range(len(payload)*8):
 pos=positions[i]*2
 data[pos]=(data[pos]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
