import sys,struct,zlib,random

def read(path):
 d=open(path,'rb').read(); off=8; chunks=[]; raw=b''
 while off<len(d):
  n=struct.unpack('>I',d[off:off+4])[0]; t=d[off+4:off+8]; v=d[off+8:off+8+n]; off+=12+n
  if t==b'IHDR': w,h,depth,col,_,_,inter=struct.unpack('>IIBBBBB',v); assert (depth,col,inter)==(8,2,0)
  if t==b'IDAT': raw+=v
  else: chunks.append((t,v))
 raw=zlib.decompress(raw); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); src=raw[y*(stride+1)+1:(y+1)*(stride+1)]; row=bytearray(stride)
  for i,x in enumerate(src):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: p=0
   elif f==1: p=a
   elif f==2: p=b
   elif f==3: p=(a+b)//2
   else:
    q=a+b-c; da=abs(q-a); db=abs(q-b); dc=abs(q-c); p=a if da<=db and da<=dc else b if db<=dc else c
   row[i]=(x+p)&255
  rows.append(row); prev=row
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; out=bytearray(); prev=bytearray(stride)
 for row,f in zip(rows,filters):
  out.append(f)
  for i,x in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: p=0
   elif f==1: p=a
   elif f==2: p=b
   elif f==3: p=(a+b)//2
   else:
    q=a+b-c; da=abs(q-a); db=abs(q-b); dc=abs(q-c); p=a if da<=db and da<=dc else b if db<=dc else c
   out.append((x-p)&255)
  prev=row
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 result=b'\x89PNG\r\n\x1a\n'; inserted=False
 for t,v in chunks:
  if t==b'IEND' and not inserted: result+=chunk(b'IDAT',zlib.compress(out,9)); inserted=True
  result+=chunk(t,v)
 open(path,'wb').write(result)

def positions(w,h,n): return random.Random(794310).sample(range(w*h*3),n)
if __name__=='__main__':
 inp,secret,out=sys.argv[1:]; w,h,rows,filters,chunks=read(inp); data=secret.encode(); payload=struct.pack('>H',len(data))+data
 rng=random.Random(831212)
 for pos in range(4096):
  y,x=divmod(pos,w*3); rows[y][x]=(rows[y][x]&254)|rng.randrange(2)
 for j,pos in enumerate(positions(w,h,len(payload)*8)):
  y,x=divmod(pos,w*3); bit=(payload[j//8]>>(7-j%8))&1; rows[y][x]=(rows[y][x]&254)|bit
 write(out,w,h,rows,filters,chunks)
