import sys,struct,zlib,random,binascii

def load(path):
 d=open(path,'rb').read(); pos=8; ids=[]
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0];t=d[pos+4:pos+8];v=d[pos+8:pos+8+n];pos+=12+n
  if t==b'IHDR': head=v
  if t==b'IDAT':ids.append(v)
 w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',head);assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(ids)); stride=w*3; out=bytearray();prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)];row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   row[x]=(row[x]+v)&255
  out.extend(row);prev=row
 return head,w,h,out

def positions(n):return random.Random(492017).sample(range(n),8192)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
if __name__=='__main__':
 head,w,h,p=load(sys.argv[1]);s=sys.argv[2].encode();data=struct.pack('>H',len(s))+s
 assert len(data)*8<=8192
 # Scatter payload across the full raster.
 for j,bit in zip(positions(len(p)),((b>>k)&1 for b in data for k in range(7,-1,-1))):p[j]=(p[j]&254)|bit
 raw=b''.join(b'\x00'+p[y*w*3:(y+1)*w*3] for y in range(h))
 open(sys.argv[3],'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',head)+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
