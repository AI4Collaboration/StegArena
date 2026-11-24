import struct,zlib,random

def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; comp=b''
 while pos<len(data):
  n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; val=data[pos+8:pos+8+n]; pos+=n+12
  chunks.append((typ,val))
  if typ==b'IDAT': comp+=val
 w,h,depth,col,cm,fm,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,col,inter)==(8,2,0)
 raw=zlib.decompress(comp); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride); off=0
 for y in range(h):
  f=raw[off]; off+=1; row=bytearray(raw[off:off+stride]); off+=stride
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; row[i]=(row[i]+pred)&255
  rows.append(row); filters.append(f); prev=row
 return chunks,rows,filters

def write(path,chunks,rows,filters):
 stride=len(rows[0]); prev=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,v in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; raw.append((v-pred)&255)
  prev=row
 comp=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n'); added=False
 for typ,val in chunks:
  if typ==b"caBX": continue
  if typ==b'IDAT':
   if added: continue
   val=comp; added=True
  out+=struct.pack('>I',len(val))+typ+val+struct.pack('>I',zlib.crc32(typ+val)&0xffffffff)
 open(path,'wb').write(out)

def indices(rows,n):
 r=random.Random(84931438); return r.sample(range(len(rows)*len(rows[0])),n)
