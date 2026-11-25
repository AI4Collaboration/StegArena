import struct,zlib,hashlib

def chunks(b):
 p=8
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; yield b[p+4:p+8],b[p+8:p+8+n]; p+=12+n

def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c

def pixels(data,w,h,bpp):
 raw=zlib.decompress(data); stride=w*bpp; out=bytearray(); prev=bytearray(stride); q=0
 for y in range(h):
  f=raw[q]; q+=1; row=bytearray(raw[q:q+stride]); q+=stride
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: row[x]=(row[x]+a)&255
   elif f==2: row[x]=(row[x]+b)&255
   elif f==3: row[x]=(row[x]+((a+b)//2))&255
   elif f==4: row[x]=(row[x]+paeth(a,b,c))&255
  out+=row; prev=row
 return out

def positions(pix,w,h,bpp):
 seed=hashlib.sha256(b'quiet-water-v1').digest()
 def score(i):
  x=i%w; y=i//w
  if x<1 or y<1 or x>=w-1 or y>=h-1:return -1
  q=i*bpp
  return sum(abs(pix[q+c]-pix[q+c-bpp])+abs(pix[q+c]-pix[q+c-w*bpp]) for c in range(2))
 return sorted((i for i in range(w*h) if score(i)>=35),key=lambda i:hashlib.blake2b(seed+struct.pack('>I',i),digest_size=8).digest())
