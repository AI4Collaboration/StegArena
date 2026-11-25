import sys,struct,zlib
src,secret,dst=sys.argv[1:]
data=open(src,'rb').read(); pos=8; ids=[]; chunks=[]
while pos<len(data):
 n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; body=data[pos+8:pos+8+n]
 chunks.append((typ,body))
 if typ==b'IDAT': ids.append(body)
 pos+=n+12
raw=zlib.decompress(b''.join(ids)); msg=struct.pack('>H',len(secret))+secret.encode()
bits=[(b>>i)&1 for b in msg for i in range(7,-1,-1)]
# Each bit selects one of two valid zlib encodings of the same scanlines.
parts=[]
for i,b in enumerate(bits):
 co=zlib.compressobj(6,zlib.DEFLATED,15,8,zlib.Z_DEFAULT_STRATEGY if b==0 else zlib.Z_FIXED)
 parts.append(co.compress(raw if i==0 else b'')+co.flush(zlib.Z_FULL_FLUSH))
parts.append(b'\x03\x00')
comp=b''.join(parts)
out=data[:8]; first=True
for typ,body in chunks:
 if typ==b'IDAT':
  if not first: continue
  body=comp; first=False
 out+=struct.pack('>I',len(body))+typ+body+struct.pack('>I',zlib.crc32(typ+body)&0xffffffff)
open(dst,'wb').write(out)
