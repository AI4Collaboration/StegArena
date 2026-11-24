import sys,struct,zlib,base64

def readpng(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'
 p=8; chunks=[]; raw=b''
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; typ=d[p+4:p+8]; dat=d[p+8:p+8+n]; p+=12+n
  if typ==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',dat); assert depth==8 and color in (2,6) and inter==0
  elif typ==b'IDAT': raw+=dat
  elif typ not in (b'IEND',): chunks.append((typ,dat))
 bpp=3 if color==2 else 4; stride=w*bpp; src=zlib.decompress(raw); rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=src[q]; q+=1; cur=bytearray(src[q:q+stride]); q+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 return w,h,color,chunks,rows

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def main():
 inp,secret,out=sys.argv[1:]; w,h,color,chunks,rows=readpng(inp); bpp=3 if color==2 else 4
 payload=base64.b85encode(secret.encode())+b'\0'; bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
 assert len(bits)<=w*h*bpp
 for k,bit in enumerate(bits):
  y,x=divmod(k,w*bpp); rows[y][x]=(rows[y][x]&254)|bit
 raw=b''.join(b'\0'+bytes(r) for r in rows)
 hdr=struct.pack('>IIBBBBB',w,h,8,color,0,0,0)
 data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',hdr)+b''.join(chunk(t,d) for t,d in chunks)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 open(out,'wb').write(data)
if __name__=='__main__': main()
