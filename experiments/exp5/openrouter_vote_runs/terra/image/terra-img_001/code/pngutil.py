import struct,zlib,random

def read(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; comp=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; t=d[pos+4:pos+8]; v=d[pos+8:pos+8+n]; pos+=n+12
  chunks.append((t,v))
  if t==b'IDAT':comp+=v
 w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(comp); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride); pos=0
 for y in range(h):
  f=raw[pos]; a=bytearray(raw[pos+1:pos+1+stride]); pos+=stride+1; filters.append(f)
  for i in range(stride):
   left=a[i-3] if i>=3 else 0; up=prev[i]; ul=prev[i-3] if i>=3 else 0
   if f==1: p=left
   elif f==2:p=up
   elif f==3:p=(left+up)//2
   elif f==4:
    x=left+up-ul; aa=abs(x-left); bb=abs(x-up); cc=abs(x-ul); p=left if aa<=bb and aa<=cc else up if bb<=cc else ul
   else:p=0
   a[i]=(a[i]+p)&255
  rows.append(a);prev=a
 return chunks,rows,filters

def write(path,chunks,rows,filters,choices=None):
 stride=len(rows[0]); prev=bytearray(stride); raw=bytearray()
 for row_index,(a,f) in enumerate(zip(rows,filters)):
  candidates=[]
  for f in range(5):
   line=bytearray(stride)
   for i,v in enumerate(a):
    l=a[i-3] if i>=3 else 0; u=prev[i]; ul=prev[i-3] if i>=3 else 0
    if f==1:p=l
    elif f==2:p=u
    elif f==3:p=(l+u)//2
    elif f==4:
     x=l+u-ul; aa=abs(x-l); bb=abs(x-u); cc=abs(x-ul);p=l if aa<=bb and aa<=cc else u if bb<=cc else ul
    else:p=0
    line[i]=(v-p)&255
   candidates.append((sum(min(v,256-v) for v in line), f, line))
  if choices is not None and row_index in choices: candidates=[x for x in candidates if x[1]%2==choices[row_index]]
  _,f,line=min(candidates,key=lambda z:z[0]);raw.append(f);raw.extend(line);prev=a
 comp=zlib.compress(raw,9); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,v in chunks:
  if t==b'IDAT':
   if done:continue
   v=comp;done=True
  out+=struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 open(path,'wb').write(out)

def positions(rows,n):
 return random.Random(72939184).sample(range(len(rows)*len(rows[0])),n)
