#!/usr/bin/env python3
import sys,struct,zlib,hashlib
from pathlib import Path
# Keep the PNG reader self-contained so decoding needs no third-party packages.
def pixels(path):
 d=Path(path).read_bytes(); p=8; raw=b''
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; p+=n+12
  if t==b'IHDR': w,h,dep,col,_,_,inter=struct.unpack('>IIBBBBB',v)
  elif t==b'IDAT': raw+=v
 bpp=3 if col==2 else 4; stride=w*bpp; s=zlib.decompress(raw); vals=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=s[q]; q+=1; r=bytearray(s[q:q+stride]); q+=stride
  for x in range(stride):
   a=r[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1:r[x]=(r[x]+a)&255
   elif f==2:r[x]=(r[x]+b)&255
   elif f==3:r[x]=(r[x]+((a+b)//2))&255
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c); r[x]=(r[x]+pr)&255
  vals.extend(r); prev=r
 return vals

def main(path):
 vals=pixels(path); n=len(vals); order=list(range(n)); seed=b'quiet-image-v1'
 for i in range(n-1,0,-1):
  seed=hashlib.sha256(seed).digest(); j=int.from_bytes(seed,'big')%(i+1); order[i],order[j]=order[j],order[i]
 def get(k):
  out=bytearray()
  for j in range(k):
   v=0
   for i in range(8):v=(v<<1)|(vals[order[j*8+i]]&1)
   out.append(v)
  return bytes(out)
 hdr=get(5); assert hdr[:3]==b'ST1'; print(get(5+int.from_bytes(hdr[3:],'big'))[5:].decode())
if __name__=='__main__':main(sys.argv[1])
