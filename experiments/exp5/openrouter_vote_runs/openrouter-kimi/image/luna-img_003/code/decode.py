#!/usr/bin/env python3
import sys,struct,zlib

def main():
 data=open(sys.argv[1],'rb').read(); p=8; ids=[]; ih=None
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]; p+=n+12
  if t==b'IHDR': ih=d
  if t==b'IDAT': ids.append(d)
 w,h,depth,ct,_,_,_=struct.unpack('>IIBBBBB',ih); bpp=3 if ct==2 else 4; stride=w*bpp; raw=zlib.decompress(b''.join(ids)); allbits=[raw[y*(stride+1)]&1 for y in range(h)]; count=100+48+8*70; bits=[allbits[(i*h)//count] for i in range(count)][100:]
 def val(pos,n):
  v=0
  for b in bits[pos:pos+n]: v=(v<<1)|b
  return v
 assert val(0,32)==int.from_bytes(b'STGW','big'); n=val(32,16); print(bytes(val(48+i*8,8) for i in range(n)).decode())
if __name__=='__main__': main()
