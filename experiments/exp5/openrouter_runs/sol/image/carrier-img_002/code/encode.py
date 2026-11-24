import sys,struct,zlib,hashlib,random

def chunk(t,d):
 return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def read(path):
 b=open(path,'rb').read(); p=8; chunks=[]
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0];t=b[p+4:p+8];d=b[p+8:p+8+n];chunks.append((t,d));p+=12+n
 h=next(d for t,d in chunks if t==b'IHDR');w,hh,depth,color,_,_,inter=struct.unpack('>IIBBBBB',h)
 assert depth==8 and color in (2,6) and not inter
 channels=3 if color==2 else 4;s=w*channels;raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT'));out=bytearray();prev=bytearray(s)
 for y in range(hh):
  f=raw[y*(s+1)];r=bytearray(raw[y*(s+1)+1:(y+1)*(s+1)])
  for x in range(s):
   a=r[x-channels] if x>=channels else 0;b=prev[x];c=prev[x-channels] if x>=channels else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   r[x]=(r[x]+v)&255
  out.extend(r);prev=r
 return chunks,w,hh,channels,out

def positions(size,n):
 r=random.Random(83726319);seen=set();out=[]
 while len(out)<n:
  v=r.randrange(size)
  if v not in seen:seen.add(v);out.append(v)
 return out

def main():
 src,secret,dst=sys.argv[1:];chunks,w,h,c,pix=read(src);msg=secret.encode();payload=struct.pack('>I',len(msg))+msg
 for i,pos in enumerate(positions(len(pix),len(payload)*8)):
  pix[pos]=(pix[pos]&254)|((payload[i//8]>>(7-i%8))&1)
 s=w*c;rows=[];prev=bytes(s)
 for y in range(h):
  row=pix[y*s:(y+1)*s];filtered=bytearray(s)
  for x in range(s):
   a=row[x-c] if x>=c else 0;b=prev[x];cc=prev[x-c] if x>=c else 0;p=a+b-cc;pa=abs(p-a);pb=abs(p-b);pc=abs(p-cc);v=a if pa<=pb and pa<=pc else b if pb<=pc else cc;filtered[x]=(row[x]-v)&255
  rows.append(b'\x04'+filtered);prev=row
 data=zlib.compress(b''.join(rows),6);out=b'\x89PNG\r\n\x1a\n';done=False
 for t,d in chunks:
  if t==b'IDAT':
   if not done:out+=chunk(t,data);done=True
  else:out+=chunk(t,d)
 open(dst,'wb').write(out)
if __name__=='__main__':main()
