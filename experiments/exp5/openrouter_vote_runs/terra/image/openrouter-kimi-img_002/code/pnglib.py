import struct,zlib,random

def load(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; comp=b''
 while pos<len(data):
  n=struct.unpack_from('>I',data,pos)[0]; typ=data[pos+4:pos+8]; val=data[pos+8:pos+8+n]; pos+=12+n
  chunks.append((typ,val))
  if typ==b'IDAT': comp+=val
  if typ==b'IEND': break
 w,h,depth,color,cm,fm,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(comp); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; row=bytearray(raw[p:p+stride]); p+=stride; filters.append(f)
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    q=a+b-c; da=abs(q-a); db=abs(q-b); dc=abs(q-c); v=a if da<=db and da<=dc else b if db<=dc else c
   else: v=0
   row[i]=(row[i]+v)&255
  rows.append(row); prev=row
 return w,h,chunks,filters,rows

def save(path,w,h,chunks,filters,rows):
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for row,f in zip(rows,filters):
  out=bytearray(stride)
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    q=a+b-c; da=abs(q-a); db=abs(q-b); dc=abs(q-c); v=a if da<=db and da<=dc else b if db<=dc else c
   else: v=0
   out[i]=(row[i]-v)&255
  raw.append(f); raw.extend(out); prev=row
 comp=zlib.compress(raw,9); result=bytearray(b'\x89PNG\r\n\x1a\n'); written=False
 for typ,val in chunks:
  if typ==b'IDAT':
   if written: continue
   val=comp; written=True
  result.extend(struct.pack('>I',len(val))+typ+val+struct.pack('>I',zlib.crc32(typ+val)&0xffffffff))
 open(path,'wb').write(result)

def positions(w,h):
 r=random.Random(123492743); return iter(r.sample(range(w*h*3), min(w*h*3, 100000)))
