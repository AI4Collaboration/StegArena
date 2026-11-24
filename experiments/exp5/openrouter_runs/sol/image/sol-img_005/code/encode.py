import sys,struct,zlib,random

def load(path):
 d=open(path,'rb').read(); chunks=[]; p=8; ids=b''
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; p+=12+n
  chunks.append((t,v))
  if t==b'IDAT':ids+=v
 w,h,depth,color,*_=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and color in (2,6)
 bpp=3 if color==2 else 4; stride=w*bpp; raw=zlib.decompress(ids); out=bytearray(); filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c; da=abs(p-a); db=abs(p-b); dc=abs(p-c); v=a if da<=db and da<=dc else b if db<=dc else c
   else:v=0
   row[x]=(row[x]+v)&255
  out.extend(row); prev=row
 return chunks,out,w,h,bpp,filters

def save(path,chunks,data,w,h,bpp,filters):
 stride=w*bpp; raw=bytearray(); prev=bytearray(stride)
 for y in range(h):
  row=data[y*stride:(y+1)*stride]; f=filters[y]; raw.append(f)
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c; da=abs(p-a); db=abs(p-b); dc=abs(p-c); v=a if da<=db and da<=dc else b if db<=dc else c
   else:v=0
   raw.append((row[x]-v)&255)
  prev=row
 result=bytearray(b'\x89PNG\r\n\x1a\n'); written=False
 for t,v in chunks:
  if t==b'IDAT':
   if written:continue
   written=True; v=zlib.compress(raw,6)
  result+=struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 open(path,'wb').write(result)

def positions(n):return random.Random(812319).sample(range(n),8192)
if __name__=='__main__':
 chunks,data,w,h,bpp,filters=load(sys.argv[1]); msg=sys.argv[2].encode(); payload=len(msg).to_bytes(2,'big')+msg
 rng=random.Random(553210)
 for p in range(2,min(len(data),3*1024),3):data[p]=(data[p]&254)|rng.randrange(2)
 assert len(payload)*8<=8192
 for i,p in enumerate(positions(len(data))[:len(payload)*8]):data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
 save(sys.argv[3],chunks,data,w,h,bpp,filters)
