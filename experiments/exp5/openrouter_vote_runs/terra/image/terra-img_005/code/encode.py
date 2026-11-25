import sys,struct,zlib
inp,secret,out=sys.argv[1:]; p=open(inp,'rb').read(); b=secret.encode(); payload=zlib.compress(b,9); assert len(payload)<256
payload=bytes([len(payload)])+payload
chunks=[]; i=8; data=b''
while i<len(p):
 n=int.from_bytes(p[i:i+4],'big');t=p[i+4:i+8];d=p[i+8:i+8+n];i+=n+12
 if t==b'IDAT': data+=d
 else: chunks.append((t,d))
assert len(data)>8192*(len(payload)+1)
output=bytearray(p[:8])
def add(t,d):
 output.extend(struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff))
add(*chunks[0]);pos=0
for v in payload:
 n=8192+v;add(b'IDAT',data[pos:pos+n]);pos+=n
while pos<len(data):
 add(b'IDAT',data[pos:pos+8192]);pos+=8192
for t,d in chunks[1:]:add(t,d)
open(out,'wb').write(output)
