import struct,zlib

def load(path):
 b=open(path,'rb').read();p=8;dat=b''
 while p<len(b):
  n=int.from_bytes(b[p:p+4],'big');t=b[p+4:p+8];v=b[p+8:p+8+n];p+=n+12
  if t==b'IHDR': head=v
  if t==b'IDAT':dat+=v
 w,h,depth,col,*_=struct.unpack('>IIBBBBB',head);assert depth==8 and col in (2,6)
 c=3 if col==2 else 4;s=w*c;raw=zlib.decompress(dat);out=bytearray();prev=bytearray(s);p=0
 for y in range(h):
  f=raw[p];p+=1;row=bytearray(raw[p:p+s]);p+=s
  for x in range(s):
   a=row[x-c] if x>=c else 0;b=prev[x];cc=prev[x-c] if x>=c else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    q=a+b-cc;aa=abs(q-a);bb=abs(q-b);ccc=abs(q-cc);v=a if aa<=bb and aa<=ccc else b if bb<=ccc else cc
   else:v=0
   row[x]=(row[x]+v)&255
  out+=row;prev=row
 return head,out,s,h

def save(path,head,data,s,h):
 def chunk(t,v):return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v))
 raw=b''.join(b'\0'+data[y*s:(y+1)*s] for y in range(h))
 open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',head)+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
