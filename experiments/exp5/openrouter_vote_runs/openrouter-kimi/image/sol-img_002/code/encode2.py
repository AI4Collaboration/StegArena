import sys,struct,zlib,binascii

def chunks(d):
 o=8
 while o<len(d):
  n=struct.unpack('>I',d[o:o+4])[0];t=d[o+4:o+8];v=d[o+8:o+8+n];yield t,v;o+=n+12

def readpng(path):
 d=open(path,'rb').read();raw=b''
 for t,v in chunks(d):
  if t==b'IHDR':w,h,depth,ct,_,_,_=struct.unpack('>IIBBBBB',v)
  elif t==b'IDAT':raw+=v
 assert depth==8 and ct==2
 stride=w*3;z=zlib.decompress(raw);rows=[];prev=bytearray(stride);p=0
 for y in range(h):
  f=z[p];p+=1;cur=bytearray(z[p:p+stride]);p+=stride
  for i in range(stride):
   a=cur[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   if f==1:cur[i]=(cur[i]+a)&255
   elif f==2:cur[i]=(cur[i]+b)&255
   elif f==3:cur[i]=(cur[i]+((a+b)//2))&255
   elif f==4:
    q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
    cur[i]=(cur[i]+pr)&255
  rows.append(cur);prev=cur
 return w,h,rows

def chunk(t,v):return struct.pack('>I',len(v))+t+v+struct.pack('>I',binascii.crc32(t+v)&0xffffffff)
def main():
 w,h,rows=readpng(sys.argv[1]);s=sys.argv[2].encode();data=struct.pack('>I',len(s))+s;bits=[(x>>i)&1 for x in data for i in range(7,-1,-1)];assert len(bits)<=h
 out=bytearray()
 for y,row in enumerate(rows):
  f=bits[y] if y<len(bits) else 0;out.append(1 if f else 2)
  if f:
   for i,v in enumerate(row):out.append((v-(row[i-3] if i>=3 else 0))&255)
  else:out.extend(row)
 d=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(out,9))+chunk(b'IEND',b'')
 open(sys.argv[3],'wb').write(d)
main()
