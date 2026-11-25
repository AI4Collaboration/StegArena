import sys,random,struct
src,secret,dst=sys.argv[1:]
data=bytearray(open(src,'rb').read());offset=12
while data[offset:offset+4]!=b'data':
 size=struct.unpack_from('<I',data,offset+4)[0];offset+=8+size+(size%2)
size=struct.unpack_from('<I',data,offset+4)[0];offset+=8
payload=secret.encode();payload=struct.pack('>H',len(payload))+payload
r=random.Random(9248713);seen=set()
for i in range(len(payload)*8):
 pos=r.randrange(size//2)
 while pos in seen:pos=r.randrange(size//2)
 seen.add(pos);at=offset+pos*2
 data[at]=(data[at]&254)|((payload[i//8]>>(7-i%8))&1)
data=data[:offset+size]
struct.pack_into('<I',data,4,len(data)-8)
open(dst,'wb').write(data)
