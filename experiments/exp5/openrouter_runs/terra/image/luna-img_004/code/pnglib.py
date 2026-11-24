import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[];i=8
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0]; t=p[i+4:i+8]; d=p[i+8:i+8+n];chunks.append((t,d));i+=12+n
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]);assert depth==8 and color==2 and inter==0
 raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; pixels=bytearray(w*h*3); filters=[];prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); a=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for x in range(stride):
   left=a[x-3] if x>=3 else 0; up=prev[x]; ul=prev[x-3] if x>=3 else 0
   if f==1:v=left
   elif f==2:v=up
   elif f==3:v=(left+up)//2
   elif f==4:
    q=left+up-ul; aa=abs(q-left);bb=abs(q-up);cc=abs(q-ul);v=left if aa<=bb and aa<=cc else up if bb<=cc else ul
   else:v=0
   a[x]=(a[x]+v)&255
  pixels[y*stride:(y+1)*stride]=a;prev=a
 return chunks,w,h,pixels,filters

def write(path,chunks,w,h,pixels,filters):
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for y in range(h):
  a=pixels[y*stride:(y+1)*stride]; f=filters[y]; raw.append(f)
  for x in range(stride):
   left=a[x-3] if x>=3 else 0;up=prev[x];ul=prev[x-3] if x>=3 else 0
   if f==1:v=left
   elif f==2:v=up
   elif f==3:v=(left+up)//2
   elif f==4:
    q=left+up-ul;aa=abs(q-left);bb=abs(q-up);cc=abs(q-ul);v=left if aa<=bb and aa<=cc else up if bb<=cc else ul
   else:v=0
   raw.append((a[x]-v)&255)
  prev=a
 compressed=zlib.compress(raw,9);out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b"tEXt" and d.startswith(b"Comment\x00"): continue
  if t==b'IDAT':
   if done:continue
   d=compressed;done=True
  out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(out)

def positions(n):
 r=random.Random(891239821);return r.sample(range(n), 65536)
