import sys,struct,zlib,random,hashlib

def load(path):
 b=open(path,'rb').read(); p=8; chunks=[]; data=b''
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]; p+=12+n
  if t==b'IDAT': data+=d
  else: chunks.append((t,d))
 w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and color==2 and inter==0
 raw=zlib.decompress(data); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; filters.append(f); r=bytearray(raw[off+1:off+1+stride])
  for i in range(stride):
   a=r[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   r[i]=(r[i]+v)&255
  rows.append(r); prev=r
 return w,h,rows,filters,chunks

def save(path,w,h,rows,filters,chunks):
 stride=w*3; out=bytearray(); prev=bytearray(stride)
 for row,f in zip(rows,filters):
  out.append(f)
  for i,x in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   out.append((x-v)&255)
  prev=row
 data=zlib.compress(out,6)
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 with open(path,'wb') as f:
  f.write(b'\x89PNG\r\n\x1a\n')
  for t,d in chunks:
   if t==b'IEND':
    for i in range(0,len(data),65536): f.write(chunk(b'IDAT',data[i:i+65536]))
   f.write(chunk(t,d))

def positions(w,h):
 return random.Random(731205817).sample(range(w*h*3), min(w*h*3,524320))

def main():
 w,h,rows,filters,chunks=load(sys.argv[1]); rng=random.Random(918273)
 # Clear the pre-existing LSB text in the source image.
 for start,channel in [(0,-1),(625*8,0),(750*8,1),(875*8,2)]:
  for i in range(72*8):
   p=start+i
   if channel>=0: p=p*3+channel
   y,x=divmod(p,w*3); rows[y][x]=(rows[y][x]&254)|rng.randrange(2)
 msg=sys.argv[2].encode(); plain=struct.pack('>I',len(msg))+msg; mask=hashlib.shake_256(b'painted dunes 2026').digest(len(plain)); payload=bytes(a^b for a,b in zip(plain,mask))
 order=random.Random(58194731).sample(range(h),h)
 if len(payload)*4>h: raise ValueError('message too long')
 for i in range(len(payload)*4):
  filters[order[i]]=1+((payload[i//4]>>(6-2*(i%4)))&3)
 save(sys.argv[3],w,h,rows,filters,chunks)
if __name__=='__main__': main()
