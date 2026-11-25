import sys,wave,random,struct,zlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=secret.encode(); payload=struct.pack('>H',len(payload))+payload+struct.pack('>I',zlib.crc32(payload))
r=random.Random(918273645)
positions=r.sample([i for i in range(len(data)//2) if abs(struct.unpack_from("<h",data,i*2)[0])>=2002],8192)
assert len(payload)*8 <= len(positions)
for j in range(len(payload)*8):
    i=positions[j]*2
    data[i]=(data[i]&254)|((payload[j//8]>>(7-j%8))&1)
original=bytearray(open(src,'rb').read())
offset=12
while original[offset:offset+4]!=b'data':
    size=struct.unpack_from('<I',original,offset+4)[0]; offset+=8+size+(size%2)
original[offset+8:offset+8+len(data)]=data
open(dst,'wb').write(original)
