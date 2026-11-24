import struct,zlib,random

def load(path):
 d=open(path,'rb').read(); pos=8; chunks=[]; raw=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; t=d[pos+4:pos+8]; v=d[pos+8:pos+8+n]; pos+=12+n
  if t==b'IHDR':
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',v)
   if (depth,color,inter)!=(8,2,0): raise ValueError('expected RGB 8-bit PNG')
  if t==b'IDAT': raw+=v
  else: chunks.append((t,v))
 raw=zlib.decompress(raw); stride=w*3; rows=[]; prev=bytearray(stride); pos=0
 for _ in range(h):
  f=raw[pos]; pos+=1; src=raw[pos:pos+stride]; pos+=stride; row=bytearray(stride)
  for i,x in enumerate(src):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: v=0
   elif f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: raise ValueError('bad filter')
   row[i]=(x+v)&255
  rows.append(row); prev=row
 return w,h,rows,chunks

def save(path,w,h,rows,chunks):
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 # adaptive filter to produce normal PNG
 out=bytearray(); prev=bytearray(w*3)
 for row in rows:
  choices=[]
  for f in (0,1,2,3,4):
   b=bytearray(len(row))
   for i,x in enumerate(row):
    a=row[i-3] if i>=3 else 0; up=prev[i]; c=prev[i-3] if i>=3 else 0
    if f==0: v=0
    elif f==1: v=a
    elif f==2: v=up
    elif f==3: v=(a+up)//2
    else:
     p=a+up-c; pa=abs(p-a); pb=abs(p-up); pc=abs(p-c); v=a if pa<=pb and pa<=pc else up if pb<=pc else c
    b[i]=(x-v)&255
   score=sum(min(x,256-x) for x in b); choices.append((score,f,b))
  _,f,b=min(choices,key=lambda x:x[0]); out.append(f); out.extend(b); prev=row
 with open(path,'wb') as f:
  f.write(b'\x89PNG\r\n\x1a\n')
  for t,v in chunks:
   if t==b'IEND': f.write(chunk(b'IDAT',zlib.compress(bytes(out),6)))
   f.write(chunk(t,v))

def positions(w,h,n):
 return random.Random(741069912).sample(range(w*h*3),n)
