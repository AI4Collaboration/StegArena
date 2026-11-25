import sys,struct,zlib,hashlib

def readpng(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; p=8; ids=[]
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; typ=d[p+4:p+8]; dat=d[p+8:p+8+n]; p+=12+n
  if typ==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',dat); assert bd==8 and ct in (2,6)
  elif typ==b'IDAT': ids.append(dat)
  elif typ==b'IEND': break
 raw=zlib.decompress(b''.join(ids)); bpp=3 if ct==2 else 4; stride=w*bpp; rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
    cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 return w,h,bpp,b''.join(rows)

def writepng(path,w,h,bpp,pix):
 ct=2 if bpp==3 else 6
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 raw=b''.join(b'\0'+pix[y*w*bpp:(y+1)*w*bpp] for y in range(h))
 open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))

def pattern(i):
 s=hashlib.sha256(b'dune-spread-v1'+struct.pack('>I',i)).digest(); return [1 if (x>>j)&1 else -1 for x in s for j in range(8) for _ in range(4)]

if __name__=='__main__':
 inp,secret,out=sys.argv[1:4]; w,h,bpp,p=readpng(inp); p=bytearray(p)
 msg=b'STG2'+struct.pack('>H',len(secret))+secret.encode()+hashlib.sha256(secret.encode()).digest()[:8]
 bits=[(b>>j)&1 for b in msg for j in range(7,-1,-1)]; size=32
 assert len(bits)<=(w//size)*(h//size)
 for i,bit in enumerate(bits):
  tx=(i%(w//size))*size; ty=(i//(w//size))*size; pn=pattern(i); sign=1 if bit else -1; k=0
  for y in range(ty,ty+size):
   for x in range(tx,tx+size):
    j=(y*w+x)*bpp+1; v=p[j]+sign*pn[k]*24; p[j]=max(0,min(255,v)); k+=1
 writepng(out,w,h,bpp,p)
