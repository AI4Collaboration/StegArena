#!/usr/bin/env python3
import sys,struct,zlib,binascii,math,random

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c

def readpng(data):
 p=8; ids=[]
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]; p+=n+12
  if t==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',d)
  elif t==b'IDAT': ids.append(d)
 assert bd==8 and ct in (2,6); bpp=3 if ct==2 else 4; raw=zlib.decompress(b''.join(ids)); stride=w*bpp
 pix=bytearray(h*stride); prev=bytearray(stride); q=0
 for y in range(h):
  f=raw[q]; q+=1; row=bytearray(raw[q:q+stride]); q+=stride
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: row[x]=(row[x]+a)&255
   elif f==2: row[x]=(row[x]+b)&255
   elif f==3: row[x]=(row[x]+((a+b)//2))&255
   elif f==4: row[x]=(row[x]+paeth(a,b,c))&255
  pix[y*stride:(y+1)*stride]=row; prev=row
 return w,h,ct,bpp,pix

def main():
 src,secret,dst=sys.argv[1:4]; w,h,ct,bpp,pix=readpng(open(src,'rb').read())
 payload=b'STG2'+struct.pack('>H',len(secret))+secret.encode(); bits=[]
 for v in payload: bits += [(v>>i)&1 for i in range(7,-1,-1)]
 # Spread redundant bits over a smooth, deterministic multi-scale signal.
 rng=random.Random(731942); n=w*h; reps=38401; total=len(bits)*reps
 delta=[0.0]*n
 for k in range(total):
  bit=bits[k//reps]; x=rng.randrange(w); y=rng.randrange(h); sign=1 if bit else -1
  # Tiny local bipolar perturbation, repeated for error correction.
  for dy,dx,a in ((0,0,1.0),(0,1,-.5),(0,-1,-.5),(1,0,-.5),(-1,0,-.5)):
   xx=x+dx; yy=y+dy
   if 0<=xx<w and 0<=yy<h: delta[yy*w+xx]+=sign*a
 scale=20.8
 for y in range(h):
  for x in range(w):
   d=int(round(delta[y*w+x]*scale)); i=(y*w+x)*bpp
   for c in range(3): pix[i+c]=max(0,min(255,pix[i+c]+d))
 raw=b''.join(b'\0'+pix[y*w*bpp:(y+1)*w*bpp] for y in range(h))
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 open(dst,'wb').write(out)
if __name__=='__main__': main()
