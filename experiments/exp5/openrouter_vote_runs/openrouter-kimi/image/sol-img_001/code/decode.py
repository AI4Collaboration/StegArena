#!/usr/bin/env python3
import sys,struct,zlib,random

def main():
 data=open(sys.argv[1],'rb').read(); p=8; ids=[]
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]; p+=n+12
  if t==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',d)
  elif t==b'IDAT': ids.append(d)
 bpp=3 if ct==2 else 4; raw=zlib.decompress(b''.join(ids)); stride=w*bpp; pix=bytearray(h*stride); prev=bytearray(stride); q=0
 def paeth(a,b,c):
  p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 for y in range(h):
  f=raw[q]; q+=1; row=bytearray(raw[q:q+stride]); q+=stride
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: row[x]=(row[x]+a)&255
   elif f==2: row[x]=(row[x]+b)&255
   elif f==3: row[x]=(row[x]+((a+b)//2))&255
   elif f==4: row[x]=(row[x]+paeth(a,b,c))&255
  pix[y*stride:(y+1)*stride]=row; prev=row
 # High-pass residual, averaged over RGB.
 res=[0.0]*(w*h)
 for y in range(1,h-1):
  for x in range(1,w-1):
   i=(y*w+x)*bpp; v=sum(pix[i:i+3])/3
   nei=0
   for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
    j=((y+dy)*w+x+dx)*bpp; nei+=sum(pix[j:j+3])/3
   res[y*w+x]=v-nei/4
 rng=random.Random(731942); reps=38401; total=576*reps; scores=[0]*576
 for k in range(total):
  x=rng.randrange(w); y=rng.randrange(h)
  if 0<x<w-1 and 0<y<h-1: scores[k//reps]+=1 if res[y*w+x]>0 else -1 if res[y*w+x]<0 else 0
 bits=[1 if s>0 else 0 for s in scores]; vals=[]
 for i in range(0,576,8): vals.append(sum(bits[i+k]<<(7-k) for k in range(8)))
 assert bytes(vals[:4])==b'STG2',bytes(vals[:8]); ln=vals[4]*256+vals[5]
 sys.stdout.write(bytes(vals[6:6+ln]).decode())
if __name__=='__main__': main()
