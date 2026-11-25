#!/usr/bin/env python3
import sys,struct,zlib,random,hashlib

def readpng(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'
 p=8; raw=b''
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; typ=d[p+4:p+8]; dat=d[p+8:p+8+n]; p+=12+n
  if typ==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',dat); assert depth==8 and color in (2,6) and inter==0
  elif typ==b'IDAT': raw+=dat
  elif typ==b'IEND': break
 bpp=3 if color==2 else 4; stride=w*bpp; src=zlib.decompress(raw); rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=src[q]; q+=1; cur=bytearray(src[q:q+stride]); q+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    cur[x]=(cur[x]+pr)&255
   elif f!=0: raise ValueError('filter')
  rows.append(cur); prev=cur
 return w,h,bpp,b''.join(rows)

def writepng(path,w,h,bpp,data):
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 raws=[]
 for y in range(h):
  row=data[y*w*bpp:(y+1)*w*bpp]; prev=data[(y-1)*w*bpp:y*w*bpp] if y else bytes(w*bpp)
  opts=[]
  for f in range(5):
   vals=[]
   for x,v in enumerate(row):
    a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
    if f==0: pr=0
    elif f==1: pr=a
    elif f==2: pr=b
    elif f==3: pr=(a+b)//2
    else:
     pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    vals.append((v-pr)&255)
   opts.append((sum(min(v,256-v) for v in vals),f,bytes(vals)))
  _,f,vals=min(opts); raws.append(bytes([f])+vals)
 raw=b''.join(raws)
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if bpp==3 else 6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 open(path,'wb').write(out)

def positions(w,h,bpp,data,n):
 # Select only busy textured pixels; selection does not depend on any LSB.
 candidates=[]
 for y in range(1,h-1):
  for x in range(1,w-1):
   i=(y*w+x)*bpp
   lum=data[i]*3+data[i+1]*6
   score=0
   for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
    j=((y+dy)*w+x+dx)*bpp; score+=abs(lum-(data[j]*3+data[j+1]*6))
   if score>=180: candidates.append((y*w+x)*bpp+2)
 seed=int.from_bytes(hashlib.sha256(struct.pack('>II',w,h)).digest(),'big')
 random.Random(seed).shuffle(candidates)
 assert len(candidates)>=n
 return candidates[:n]

if __name__ == '__main__':
 inp,secret,out=sys.argv[1:]
 w,h,bpp,data=readpng(inp); data=bytearray(data)
 payload=struct.pack('>I',len(secret.encode()))+secret.encode()
 bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
 pos=positions(w,h,bpp,data,len(bits))
 for p,b in zip(pos,bits): data[p]=(data[p]&254)|b
 writepng(out,w,h,bpp,data)
