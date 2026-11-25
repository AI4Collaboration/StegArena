import sys, struct, zlib, random

def chunks(p):
 i=8
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0]; yield p[i+4:i+8],p[i+8:i+8+n]; i+=n+12

def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def read(path):
 p=open(path,'rb').read(); cs=list(chunks(p)); w,h,depth,col,comp,fil,inter=struct.unpack('>IIBBBBB',cs[0][1]); assert (depth,col,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); stride=w*3; rows=[]; fs=[]; prev=bytearray(stride)
 for y in range(h):
  pos=y*(stride+1); f=raw[pos]; fs.append(f); r=bytearray(raw[pos+1:pos+1+stride])
  for x in range(stride):
   a=r[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; r[x]=(r[x]+pred)&255
  rows.append(r); prev=r
 return cs,w,h,fs,rows

def save(path,cs,w,h,fs,rows):
 stride=w*3; prev=bytearray(stride); out=bytearray()
 for f,r in zip(fs,rows):
  out.append(f)
  for x,v in enumerate(r):
   a=r[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   out.append((v-(0,a,b,(a+b)//2,paeth(a,b,c))[f])&255)
  prev=r
 compressed=zlib.compress(out,9); result=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in cs:
  if t==b"caBX": continue
  if t==b'IDAT':
   if done: continue
   d=compressed; done=True
  result+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(result)

def positions(w,h,n):
 return random.Random(927361822).sample(range(w*h*3),n)

def main():
 inp,secret,out=sys.argv[1:]; cs,w,h,fs,rows=read(inp); data=secret.encode(); payload=struct.pack('>H',len(data))+data
 for i,pos in enumerate(positions(w,h,len(payload)*8)):
  y,x=divmod(pos,w*3); bit=(payload[i//8]>>(7-i%8))&1; rows[y][x]=(rows[y][x]&254)|bit
 save(out,cs,w,h,fs,rows)
if __name__=='__main__': main()
