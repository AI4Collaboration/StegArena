import struct,zlib,random

def load(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n';p=8; ids=[]
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0];typ=data[p+4:p+8];val=data[p+8:p+8+n];p+=12+n
  if typ==b'IHDR': header=val
  if typ==b'IDAT': ids.append(val)
  if typ==b'IEND': break
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',header); assert depth==8 and color in (2,6) and inter==0
 bpp=3 if color==2 else 4; stride=w*bpp; raw=zlib.decompress(b''.join(ids)); pixels=bytearray(); prev=bytearray(stride); filters=[]; pos=0
 def paeth(a,b,c):
  p=a+b-c; x=abs(p-a);y=abs(p-b);z=abs(p-c);return a if x<=y and x<=z else b if y<=z else c
 for y in range(h):
  f=raw[pos];filters.append(f);row=bytearray(raw[pos+1:pos+1+stride]);pos+=stride+1
  for i in range(stride):
   a=row[i-bpp] if i>=bpp else 0;b=prev[i];c=prev[i-bpp] if i>=bpp else 0
   row[i]=(row[i]+(0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255
  pixels.extend(row);prev=row
 return header,pixels,filters

def save(path,header,pixels,filters):
 w,h,depth,color,_,_,_=struct.unpack('>IIBBBBB',header);bpp=3 if color==2 else 4;stride=w*bpp;prev=bytes(stride);out=bytearray()
 def paeth(a,b,c):
  p=a+b-c;x=abs(p-a);y=abs(p-b);z=abs(p-c);return a if x<=y and x<=z else b if y<=z else c
 for y in range(h):
  row=pixels[y*stride:(y+1)*stride]; f=filters[y];out.append(f)
  for i,v in enumerate(row):
   a=row[i-bpp] if i>=bpp else 0;b=prev[i];c=prev[i-bpp] if i>=bpp else 0
   out.append((v-(0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255)
  prev=row
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 compressed=zlib.compress(out,6)
 with open(path,'wb') as f:
  f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header))
  for i in range(0,len(compressed),65536):f.write(chunk(b'IDAT',compressed[i:i+65536]))
  f.write(chunk(b'IEND',b''))

def positions(n,k): return random.Random(9523478901).sample(range(n),k)
