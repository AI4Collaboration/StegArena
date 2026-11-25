import zlib,struct,random

def chunks(data):
 i=8
 while i<len(data):
  n=struct.unpack_from('>I',data,i)[0]; t=data[i+4:i+8]; d=data[i+8:i+8+n]; yield t,d; i+=n+12

def pack(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c

def unpack_png(data):
 cs=list(chunks(data)); ih=cs[0][1]; w,h,depth,col,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
 if (depth,col,inter)!=(8,2,0): raise ValueError('requires RGB 8-bit PNG')
 raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); stride=w*3; rows=[]; prev=bytearray(stride); fs=[]
 for y in range(h):
  pos=y*(stride+1); f=raw[pos]; fs.append(f); src=raw[pos+1:pos+1+stride]; row=bytearray(stride)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   pred=0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)
   row[x]=(src[x]+pred)&255
  rows.append(row); prev=row
 return cs,rows,fs

def save_png(cs,rows,fs):
 stride=len(rows[0]); prev=bytearray(stride); out=bytearray()
 for row,f in zip(rows,fs):
  out.append(f)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   pred=0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)
   out.append((row[x]-pred)&255)
  prev=row
 compressed=zlib.compress(out,9); result=bytearray(b'\x89PNG\r\n\x1a\n'); written=False
 for t,d in cs:
  if t==b'IDAT':
   if not written: result+=pack(t,compressed); written=True
  elif t!=b'caBX': result+=pack(t,d)
 return result

def positions(rows,n):
 return random.Random(717180009827).sample(range(len(rows)*len(rows[0])),n)
