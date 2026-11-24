import struct,zlib,random

def read(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[]; pos=8; compressed=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; t=d[pos+4:pos+8]; v=d[pos+8:pos+8+n]; pos+=12+n; chunks.append((t,v))
  if t==b'IDAT': compressed+=v
 w,h,depth,ctype,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and ctype==2 and inter==0
 raw=zlib.decompress(compressed); stride=w*3; rows=[]; filters=[]; prior=bytearray(stride)
 for y in range(h):
  start=y*(stride+1); f=raw[start]; s=raw[start+1:start+1+stride]; row=bytearray(stride)
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prior[i]; c=prior[i-3] if i>=3 else 0
   if f==0: p=0
   elif f==1: p=a
   elif f==2: p=b
   elif f==3: p=(a+b)//2
   else:
    q=a+b-c; x=abs(q-a); y1=abs(q-b); z=abs(q-c); p=a if x<=y1 and x<=z else (b if y1<=z else c)
   row[i]=(s[i]+p)&255
  rows.append(row); filters.append(f); prior=row
 return chunks,rows,filters

def write(path,chunks,rows,filters):
 raw=bytearray(); prior=bytearray(len(rows[0])); stride=len(prior)
 for row,f in zip(rows,filters):
  raw.append(f)
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prior[i]; c=prior[i-3] if i>=3 else 0
   if f==0:p=0
   elif f==1:p=a
   elif f==2:p=b
   elif f==3:p=(a+b)//2
   else:
    q=a+b-c; x=abs(q-a); y=abs(q-b); z=abs(q-c); p=a if x<=y and x<=z else (b if y<=z else c)
   raw.append((row[i]-p)&255)
  prior=row
 data=zlib.compress(raw,9); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,v in chunks:
  if t==b'IDAT':
   if done: continue
   v=data; done=True
  out+=struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 open(path,'wb').write(out)

def positions(rows):
 return random.Random(72006123).sample(range(len(rows)*len(rows[0])), 65536)
