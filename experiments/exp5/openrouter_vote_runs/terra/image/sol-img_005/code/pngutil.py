import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; dat=b''
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n]; pos+=12+n
  if t==b'IHDR':
   w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',d); assert depth==8 and color==2 and inter==0; stride=w*3
  if t==b'IDAT': dat+=d
  else: chunks.append((t,d))
 raw=zlib.decompress(dat); rows=[]; filters=[]; prev=bytearray(stride); idx=0
 for y in range(h):
  f=raw[idx]; filters.append(f); a=bytearray(raw[idx+1:idx+1+stride]); idx+=stride+1
  if f==1:
   for i in range(3,stride): a[i]=(a[i]+a[i-3])&255
  elif f==2:
   for i in range(stride): a[i]=(a[i]+prev[i])&255
  elif f==3:
   for i in range(stride): a[i]=(a[i]+((a[i-3] if i>=3 else 0)+prev[i])//2)&255
  elif f==4:
   for i in range(stride):
    left=a[i-3] if i>=3 else 0; up=prev[i]; ul=prev[i-3] if i>=3 else 0; p=left+up-ul; pa=abs(p-left); pb=abs(p-up); pc=abs(p-ul); a[i]=(a[i]+(left if pa<=pb and pa<=pc else up if pb<=pc else ul))&255
  elif f!=0: raise ValueError('bad filter')
  rows.append(a); prev=a
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; prev=bytearray(stride); out=bytearray()
 for row,f in zip(rows,filters):
  out.append(f); a=bytearray(stride)
  for i in range(stride):
   left=row[i-3] if i>=3 else 0; up=prev[i]; ul=prev[i-3] if i>=3 else 0
   if f==0: pred=0
   elif f==1: pred=left
   elif f==2: pred=up
   elif f==3: pred=(left+up)//2
   else:
    p=left+up-ul; pa=abs(p-left); pb=abs(p-up); pc=abs(p-ul); pred=left if pa<=pb and pa<=pc else up if pb<=pc else ul
   a[i]=(row[i]-pred)&255
  out.extend(a); prev=row
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 result=b'\x89PNG\r\n\x1a\n'; compressed=zlib.compress(out,6)
 for t,d in chunks:
  if t==b'IEND': result+=chunk(b'IDAT',compressed)
  result+=chunk(t,d)
 open(path,'wb').write(result)

def positions(n):
 r=random.Random(998613354); seen=set()
 while True:
  x=r.randrange(n)
  if x not in seen: seen.add(x); yield x
