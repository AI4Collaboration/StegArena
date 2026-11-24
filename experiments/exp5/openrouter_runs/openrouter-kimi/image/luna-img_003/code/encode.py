#!/usr/bin/env python3
import sys,struct,zlib,random,hashlib,binascii

def chunks(d):
 p=8
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]
  yield t,v
  p+=n+12

def raw_pixels(d):
 w=h=ct=None; ids=[]
 for t,v in chunks(d):
  if t==b'IHDR': w,h,bd,ct,comp,filt,inter=struct.unpack('>IIBBBBB',v)
  elif t==b'IDAT': ids.append(v)
 if bd!=8 or ct not in (2,6) or inter!=0: raise ValueError('requires non-interlaced 8-bit RGB/RGBA PNG')
 bpp=3 if ct==2 else 4; stride=w*bpp; raw=zlib.decompress(b''.join(ids)); out=bytearray(); prev=bytearray(stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; row=bytearray(raw[p:p+stride]); p+=stride
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: row[x]=(row[x]+a)&255
   elif f==2: row[x]=(row[x]+b)&255
   elif f==3: row[x]=(row[x]+((a+b)//2))&255
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    row[x]=(row[x]+pr)&255
   elif f!=0: raise ValueError('bad filter')
  out+=b'\0'+row; prev=row
 return w,h,bpp,out

def main(inp,secret,outp):
 d=open(inp,'rb').read(); w,h,bpp,pix=raw_pixels(d)
 payload=secret.encode(); msg=b'SG1'+struct.pack('>H',len(payload))+payload+hashlib.sha256(payload).digest()[:4]
 bits=[(v>>(7-i))&1 for v in msg for i in range(8)]
 n=w*h*bpp; rng=random.Random('sparse-png-stego-v1'); pos=rng.sample(range(n),len(bits))
 for j,bit in enumerate(bits):
  k=pos[j]+(j//(w*h*bpp)+1)*0 # positions index channel bytes, excluding filter bytes
  row=k//(w*bpp); off=k%(w*bpp); idx=row*(w*bpp+1)+1+off
  pix[idx]=(pix[idx]&254)|bit
 comp=zlib.compress(bytes(pix),9); out=bytearray(d[:8])
 for t,v in chunks(d):
  if t==b'IDAT':
   if ids_done if False else False: pass
   continue
  out+=struct.pack('>I',len(v))+t+v+struct.pack('>I',binascii.crc32(t+v)&0xffffffff)
  if t==b'IHDR': out+=struct.pack('>I',len(comp))+b'IDAT'+comp+struct.pack('>I',binascii.crc32(b'IDAT'+comp)&0xffffffff)
 open(outp,'wb').write(out)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
