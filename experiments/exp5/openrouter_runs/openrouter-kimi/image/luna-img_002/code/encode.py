import sys,struct,zlib,binascii
src,secret,out=sys.argv[1:]
data=open(src,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'
pos=8; chunks=[]; raw=b''
while pos<len(data):
 n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; body=data[pos+8:pos+8+n]
 if typ==b'IDAT': raw+=body
 chunks.append((typ,body)); pos+=n+12
pix=bytearray(zlib.decompress(raw)); payload=b'STEG'+struct.pack('>I',len(secret.encode()))+secret.encode()
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
for i,b in enumerate(bits): pix[i]=(pix[i]&223)|(b<<5)
comp=zlib.compress(bytes(pix),9)
res=bytearray(data[:8]); done=False
for typ,body in chunks:
 if typ==b'IDAT':
  if done: continue
  body=comp; done=True
 res+=struct.pack('>I',len(body))+typ+body+struct.pack('>I',binascii.crc32(typ+body)&0xffffffff)
open(out,'wb').write(res)
