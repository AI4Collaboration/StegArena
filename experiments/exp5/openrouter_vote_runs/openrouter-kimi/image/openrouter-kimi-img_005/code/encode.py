import sys,struct,zlib

def chunks(d):
 p=8
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; yield d[p+4:p+8],d[p+8:p+8+n]; p+=n+12

def emit(out,t,v): out.extend(struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff))
d=open(sys.argv[1],'rb').read(); msg=sys.argv[2].encode(); payload=struct.pack('>I',len(msg))+msg
cs=list(chunks(d)); compressed=b''.join(v for t,v in cs if t==b'IDAT'); out=bytearray(d[:8]); pos=0; i=0
for t,v in cs:
 if t==b'IDAT': continue
 if t==b'IEND':
  while pos<len(compressed):
   if i<len(payload): n=4096+payload[i]
   else: n=min(65536,len(compressed)-pos)
   n=min(n,len(compressed)-pos); emit(out,b'IDAT',compressed[pos:pos+n]); pos+=n; i+=1
 emit(out,t,v)
open(sys.argv[3],'wb').write(out)
