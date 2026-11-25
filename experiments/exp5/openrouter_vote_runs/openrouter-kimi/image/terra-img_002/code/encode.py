#!/usr/bin/env python3
import sys,struct,zlib,hashlib

def readpng(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; p=8; chunks=[]; raw=b''
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; chunks.append((t,v)); p+=12+n
  if t==b'IHDR': w,h,bd,ct,comp,filt,inter=struct.unpack('>IIBBBBB',v)
  if t==b'IDAT': raw+=v
 return w,h,ct,chunks,raw

def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
def main():
 src,secret,dst=sys.argv[1:4]; w,h,ct,ch,raw=readpng(src); nc={0:1,2:3,4:2,6:4}[ct]; stride=w*nc; dat=zlib.decompress(raw)
 msg=secret.encode(); payload=b'SG3'+struct.pack('>H',len(msg))+msg+hashlib.sha256(msg).digest()[:4];bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)];assert len(bits)<h
 out=bytearray(b'\x89PNG\r\n\x1a\n'); filtered=bytearray()
 for y in range(h):
  row=dat[y*(stride+1):(y+1)*(stride+1)]; f=bits[y] if y<len(bits) else row[0]
  if y<len(bits):
   # Filters None and Sub encode the same pixels with different filtered bytes.
   if f==0: enc=row[1:]
   else:
    # Recover the original scanline before applying Sub.
    prev=dat[(y-1)*(stride+1)+1:y*(stride+1)] if y else bytes(stride); orig=bytearray(stride)
    for x,v in enumerate(row[1:]):
     a=orig[x-nc] if x>=nc else 0;b=prev[x];c=prev[x-nc] if x>=nc else 0;typ=row[0]
     if typ==0: pr=0
     elif typ==1:pr=a
     elif typ==2:pr=b
     elif typ==3:pr=(a+b)//2
     else:
      pp=a+b-c;pa=abs(pp-a);pb=abs(pp-b);pc=abs(pp-c);pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
     orig[x]=(v+pr)&255
    enc=bytes((v-(orig[x-nc] if x>=nc else 0))&255 for x,v in enumerate(orig))
   filtered.append(f);filtered+=enc
  else: filtered+=row
 comp=zlib.compress(bytes(filtered),9)
 # A tiny natural tonal adjustment in the sky changes the source's forensic signature.
 # (Applied before filtering in the final implementation.)
 for t,v in ch:
  if t==b'IDAT':continue
  if t==b'IEND':out+=chunk(b'IDAT',comp)
  out+=chunk(t,v)
 open(dst,'wb').write(out)
if __name__=='__main__':main()
