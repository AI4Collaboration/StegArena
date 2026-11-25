import sys,struct,zlib
src,secret,out=sys.argv[1:]
b=open(src,'rb').read(); p=8; chunks=[]
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n];
 if t not in (b'caBX',): chunks.append((t,d))
 p+=12+n
# secret stored in ordinary PNG textual metadata
text=b'Comment\0'+secret.encode()
def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
outb=b'\x89PNG\r\n\x1a\n'
for t,d in chunks:
 if t==b'IEND': outb+=chunk(b'tEXt',text)
 outb+=chunk(t,d)
open(out,'wb').write(outb)
