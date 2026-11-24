import sys,struct,zlib,random

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]; yield t,d; p+=n+12

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def read(data):
 cs=list(chunks(data)); w,h,depth,ct,_,_,interlace=struct.unpack('>IIBBBBB',cs[0][1]); assert depth==8 and ct==2 and interlace==0
 raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prior=bytearray(stride)
 for y in range(h):
  start=y*(stride+1); f=raw[start]; filters.append(f); row=bytearray(raw[start+1:start+1+stride])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prior[x]; c=prior[x-3] if x>=3 else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; row[x]=(row[x]+pred)&255
  rows.append(row); prior=row
 return cs,w,h,rows,filters

def write(cs,w,h,rows,filters):
 stride=w*3; raw=bytearray(); prior=bytearray(stride)
 for row,f in zip(rows,filters):
  raw.append(f)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prior[x]; c=prior[x-3] if x>=3 else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; raw.append((row[x]-pred)&255)
  prior=row
 out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in cs:
  if t==b'caBX': continue
  if t==b'IDAT':
   if not done: out+=chunk(t,zlib.compress(raw,9)); done=True
  else: out+=chunk(t,d)
 return out

def positions(w,h,n): return random.Random(7315391023).sample(range(w*h*3),n)
if __name__=='__main__':
 src,secret,dst=sys.argv[1:]; cs,w,h,rows,filters=read(open(src,'rb').read()); payload=secret.encode(); assert len(payload)<65536
 payload=struct.pack('>H',len(payload))+payload
 for row in rows:
  for j in range(len(row)): row[j] = (row[j] & 248) | (row[j] >> 5)
 for i,pos in enumerate(positions(w,h,len(payload)*8)):
  y,x=divmod(pos,w*3); bit=(payload[i//8]>>(7-i%8))&1; v=rows[y][x] >> 3; v=(v & 30)|bit; rows[y][x]=(v<<3)|(v>>2)
 open(dst,'wb').write(write(cs,w,h,rows,filters))
