import sys,struct,zlib
src,secret,dst=sys.argv[1:]; b=open(src,'rb').read(); p=8; pre=b[:8]; post=b''; ids=[]
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]; p+=n+12
 if t==b'IDAT': ids.append(d)
 elif t==b'IEND': post+=b[p-n-12:p]
 else: pre+=b[p-n-12:p]
data=b''.join(ids); msg=secret.encode(); bits=[int(x) for x in ''.join(f'{v:08b}' for v in struct.pack('>I',len(msg))+msg)]
def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
out=pre; q=0
for bit in bits:
 n=65536+bit; out+=chunk(b'IDAT',data[q:q+n]); q+=n
while q<len(data):
 rem=len(data)-q
 if rem<=65537:
  out+=chunk(b'IDAT',data[q:]); q=len(data); break
 n=65536; out+=chunk(b'IDAT',data[q:q+n]); q+=n
open(dst,'wb').write(out+post)
