import sys,struct,zlib,binascii
src,secret,out=sys.argv[1:]
d=open(src,'rb').read(); pos=8; chunks=[]
while pos<len(d):
 n=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; dat=d[pos+8:pos+8+n]; chunks.append((typ,dat)); pos+=n+12
payload=secret.encode()
# Place after zlib stream as unused trailing bytes in concatenated image data.
joined=b''.join(v for t,v in chunks if t==b'IDAT')
joined+=b'\x00HIDDEN:'+payload
outchunks=[]; emitted=False
for t,v in chunks:
 if t==b'IDAT':
  if not emitted: outchunks.append((t,joined)); emitted=True
 else: outchunks.append((t,v))
with open(out,'wb') as f:
 f.write(b'\x89PNG\r\n\x1a\n')
 for t,v in outchunks:f.write(struct.pack('>I',len(v))+t+v+struct.pack('>I',binascii.crc32(t+v)&0xffffffff))
