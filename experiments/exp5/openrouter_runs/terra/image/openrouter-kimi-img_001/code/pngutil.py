import struct,zlib

def read(path):
 p=open(path,'rb').read(); pos=8; chunks=[]; data=b''
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n]; pos+=n+12
  if t==b'IDAT': data+=d
  else: chunks.append((t,d))
 ih=chunks[0][1]; w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',ih)
 assert depth==8 and color==2 and not inter
 raw=zlib.decompress(data); stride=w*3; pix=bytearray(); filters=[]; prev=bytearray(stride)
 for y in range(h):
  line=raw[y*(stride+1):(y+1)*(stride+1)]; f=line[0]; filters.append(f); out=bytearray(stride)
  for i,v in enumerate(line[1:]):
   a=out[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: pred=0
   elif f==1: pred=a
   elif f==2: pred=b
   elif f==3: pred=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
   out[i]=(v+pred)&255
  pix.extend(out); prev=out
 return w,h,pix,filters,chunks

def write(path,w,h,pix,filters,chunks):
 stride=w*3; raw=bytearray();prev=bytearray(stride)
 for y in range(h):
  line=pix[y*stride:(y+1)*stride]; f=filters[y];raw.append(f)
  for i,v in enumerate(line):
   a=line[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: pred=0
   elif f==1: pred=a
   elif f==2: pred=b
   elif f==3: pred=(a+b)//2
   else:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
   raw.append((v-pred)&255)
  prev=line
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 compressed=zlib.compress(raw,6)
 with open(path,'wb') as o:
  o.write(b'\x89PNG\r\n\x1a\n')
  for t,d in chunks:
   if t==b'IEND':
    for i in range(0,len(compressed),65536):o.write(chunk(b'IDAT',compressed[i:i+65536]))
   o.write(chunk(t,d))
