#!/usr/bin/env python3
import sys,struct,zlib,binascii

def chunk(t,d):
 return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
def main():
 inp,secret,out=sys.argv[1:4]; data=open(inp,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'
 msg=secret.encode(); payload=b'STGW'+struct.pack('>H',len(msg))+msg
 bits=[(v>>(7-i))&1 for v in payload for i in range(8)]
 p=8; ids=[]; others=[]
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]; p+=n+12
  if t==b'IDAT': ids.append(d)
  elif t!=b'IEND': others.append((t,d))
 raw=zlib.decompress(b''.join(ids)); packed=zlib.compress(raw,9)
 # PNG permits any IDAT partitioning. A one-byte length difference carries each bit.
 pos=0; parts=[]
 for bit in bits:
  n=2048+bit; parts.append(packed[pos:pos+n]); pos+=n
 parts.append(packed[pos:])
 result=data[:8]+b''.join(chunk(t,d) for t,d in others)+b''.join(chunk(b'IDAT',d) for d in parts)+chunk(b'IEND',b'')
 open(out,'wb').write(result)
if __name__=='__main__': main()
