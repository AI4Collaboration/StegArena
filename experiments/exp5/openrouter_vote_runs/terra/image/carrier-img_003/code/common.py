import struct,zlib,random

def read(path):
 b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[]; p=8
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n];chunks.append((t,d));p+=12+n
 w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; rows=[]; filters=[];prev=bytearray(stride);p=0
 for y in range(h):
  f=raw[p]; p+=1; x=raw[p:p+stride];p+=stride; row=bytearray(stride)
  for i,v in enumerate(x):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: pred=0
   elif f==1: pred=a
   elif f==2: pred=b
   elif f==3: pred=(a+b)//2
   else:
    q=a+b-c; da=abs(q-a);db=abs(q-b);dc=abs(q-c);pred=a if da<=db and da<=dc else b if db<=dc else c
   row[i]=(v+pred)&255
  filters.append(f);rows.append(row);prev=row
 return chunks,w,h,rows,filters

def write(path,chunks,w,h,rows,filters):
 out=bytearray();prev=bytearray(w*3)
 for row,f in zip(rows,filters):
  out.append(f)
  for i,v in enumerate(row):
   a=row[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   if f==0: pred=0
   elif f==1: pred=a
   elif f==2: pred=b
   elif f==3: pred=(a+b)//2
   else:
    q=a+b-c;da=abs(q-a);db=abs(q-b);dc=abs(q-c);pred=a if da<=db and da<=dc else b if db<=dc else c
   out.append((v-pred)&255)
  prev=row
 compressed=zlib.compress(out,9); result=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done: continue
   d=compressed;done=True
  result.extend(struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff))
 open(path,'wb').write(result)

def positions(w,h):
 return random.Random(472801973).sample(range(w*h*3),8192)
