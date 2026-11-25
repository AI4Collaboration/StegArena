import sys,struct,zlib,random

def read(path):
 p=open(path,'rb').read();pos=8;data=b''
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0];typ=p[pos+4:pos+8];v=p[pos+8:pos+8+n];pos+=12+n
  if typ==b'IHDR': hdr=v
  if typ==b'IDAT': data+=v
 w,h,depth,col,*_=struct.unpack('>IIBBBBB',hdr);assert depth==8 and col==2
 raw=zlib.decompress(data);stride=w*3;out=bytearray();prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)];row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   row[x]=(row[x]+v)&255
  out.extend(row);prev=row
 return hdr,out

def indices(n,count):return random.Random(291735).sample(range(n),4096)[:count]
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
if __name__=='__main__':
 hdr,p=read(sys.argv[1]);s=sys.argv[2].encode();data=struct.pack('>H',len(s))+s
 for i,j in enumerate(indices(len(p),len(data)*8)):p[j]=(p[j]&254)|((data[i//8]>>(7-i%8))&1)
 orig=open(sys.argv[1],'rb').read();pos=8;compressed=b''
 while pos<len(orig):
  n=int.from_bytes(orig[pos:pos+4],'big')
  if orig[pos+4:pos+8]==b'IDAT':compressed+=orig[pos+8:pos+8+n]
  pos+=n+12
 source=zlib.decompress(compressed);w,h,*_=struct.unpack('>IIBBBBB',hdr);stride=w*3;raw=bytearray();prev=bytearray(stride)
 for y in range(h):
  f=source[y*(stride+1)];row=p[y*stride:(y+1)*stride];raw.append(f)
  for x,v in enumerate(row):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1:q=a
   elif f==2:q=b
   elif f==3:q=(a+b)//2
   elif f==4:
    t=a+b-c;pa=abs(t-a);pb=abs(t-b);pc=abs(t-c);q=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:q=0
   raw.append((v-q)&255)
  prev=row
 open(sys.argv[3],'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',hdr)+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
