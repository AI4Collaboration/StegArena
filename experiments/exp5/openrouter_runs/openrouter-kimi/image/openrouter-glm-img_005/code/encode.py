import sys,struct,zlib
src,secret,dst=sys.argv[1:]
data=open(src,'rb').read(); pos=8; ids=[]
while pos<len(data):
 n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]
 if typ==b'IDAT': ids.append(data[pos+8:pos+8+n])
 pos+=n+12
raw=bytearray(zlib.decompress(b''.join(ids)))
w,h=struct.unpack('>II',data[16:24]); stride=w*3

for row in range(h):
 for col in range(stride): raw[row*(stride+1)+1+col]=(raw[row*(stride+1)+1+col]&254)|((raw[row*(stride+1)+1+col]&128)>>7)
payload=secret.encode(); bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
# Header gives robust framing; payload is spread through ordinary pixel LSBs.
msg=len(payload).to_bytes(2,'big')+payload
bits=[(b>>i)&1 for b in msg for i in range(7,-1,-1)]
for i,bit in enumerate(bits):
 row=i//stride; col=i%stride
 raw[row*(stride+1)+1+col]=(raw[row*(stride+1)+1+col]&253)|(bit<<1)
comp=zlib.compress(bytes(raw),6)
out=bytearray(data[:8])
def chunk(t,d):
 out.extend(struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff))
chunk(b'IHDR',data[16:29]); chunk(b'IDAT',comp); chunk(b'IEND',b'')
open(dst,'wb').write(out)
