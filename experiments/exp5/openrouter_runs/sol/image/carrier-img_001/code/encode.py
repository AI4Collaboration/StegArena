import sys,struct,zlib,random,hashlib
SIGN=b'\x89PNG\r\n\x1a\n'
def read(path):
 b=open(path,'rb').read(); p=8; data=b''
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n];p+=12+n
  if t==b'IHDR': hdr=d
  if t==b'IDAT': data+=d
 w,h,depth,col,_,_,inter=struct.unpack('>IIBBBBB',hdr)
 assert depth==8 and col in (2,6) and inter==0
 stride=w*(3 if col==2 else 4); c=3 if col==2 else 4
 raw=zlib.decompress(data); out=bytearray(); prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)];row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for i in range(stride):
   a=row[i-c] if i>=c else 0;b=prev[i];cc=prev[i-c] if i>=c else 0
   if f==1: v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-cc;pa=abs(p-a);pb=abs(p-b);pc=abs(p-cc);v=a if pa<=pb and pa<=pc else b if pb<=pc else cc
   else:v=0
   row[i]=(row[i]+v)&255
  out+=row;prev=row
 return hdr,out,stride,h

def positions(n,count):
 r=random.Random(591832071);seen=set();out=[]
 while len(out)<count:
  p=r.randrange(n)
  if p not in seen:seen.add(p);out.append(p)
 return out
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def main():
 hdr,pix,stride,h=read(sys.argv[1]);msg=sys.argv[2].encode();payload=struct.pack('>H',len(msg))+msg
 mask=hashlib.shake_256(b'landscape-v1').digest(len(payload));payload=bytes(a^b for a,b in zip(payload,mask))
 for j,pos in enumerate(positions(len(pix),len(payload)*8)):
  pix[pos]=(pix[pos]&254)|((payload[j//8]>>(7-j%8))&1)
 raw=b''.join(b'\0'+pix[y*stride:(y+1)*stride] for y in range(h))
 open(sys.argv[3],'wb').write(SIGN+chunk(b'IHDR',hdr)+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
if __name__=='__main__':main()
