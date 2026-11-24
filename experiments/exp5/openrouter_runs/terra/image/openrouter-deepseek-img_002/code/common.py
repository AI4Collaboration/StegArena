import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); pos=8; chunks=[]; ids=[]
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; typ=p[pos+4:pos+8]; data=p[pos+8:pos+8+n]; chunks.append((typ,data)); pos+=n+12
  if typ==b'IDAT': ids.append(data)
 w,h,depth,ct,_,_,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and ct==2 and inter==0
 raw=zlib.decompress(b''.join(ids)); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  j=y*(stride+1); f=raw[j]; a=bytearray(raw[j+1:j+1+stride]); filters.append(f)
  for x in range(stride):
   left=a[x-3] if x>=3 else 0; up=prev[x]; ul=prev[x-3] if x>=3 else 0
   if f==1: v=left
   elif f==2: v=up
   elif f==3: v=(left+up)//2
   elif f==4:
    q=left+up-ul; pa=abs(q-left); pb=abs(q-up); pc=abs(q-ul); v=left if pa<=pb and pa<=pc else up if pb<=pc else ul
   else: v=0
   a[x]=(a[x]+v)&255
  rows.append(a); prev=a
 return chunks,rows,filters

def write(path,chunks,rows,filters):
 stride=len(rows[0]); prev=bytearray(stride); raw=bytearray()
 for a,f in zip(rows,filters):
  raw.append(f); b=bytearray(stride)
  for x in range(stride):
   left=a[x-3] if x>=3 else 0; up=prev[x]; ul=prev[x-3] if x>=3 else 0
   if f==1: v=left
   elif f==2: v=up
   elif f==3: v=(left+up)//2
   elif f==4:
    q=left+up-ul; pa=abs(q-left); pb=abs(q-up); pc=abs(q-ul); v=left if pa<=pb and pa<=pc else up if pb<=pc else ul
   else: v=0
   b[x]=(a[x]-v)&255
  raw.extend(b); prev=a
 data=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for typ,val in chunks:
  if typ==b'IDAT':
   if done: continue
   val=data; done=True
  out.extend(struct.pack('>I',len(val))+typ+val+struct.pack('>I',zlib.crc32(typ+val)&0xffffffff))
 open(path,'wb').write(out)

def positions(rows,n):
 return random.Random(81352958).sample(range(len(rows)*len(rows[0])),n)
