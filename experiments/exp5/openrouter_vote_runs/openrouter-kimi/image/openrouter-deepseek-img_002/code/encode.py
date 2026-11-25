import sys,struct,zlib,random

def readpng(p):
 d=open(p,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'
 pos=8; dat=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; x=d[pos+8:pos+8+n]; pos+=12+n
  if typ==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',x); assert depth==8 and color in (2,6) and inter==0
  elif typ==b'IDAT': dat+=x
 raw=zlib.decompress(dat); bpp=3 if color==2 else 4; stride=w*bpp; rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
  for i in range(stride):
   a=cur[i-bpp] if i>=bpp else 0; b=prev[i]; c=prev[i-bpp] if i>=bpp else 0
   if f==1: cur[i]=(cur[i]+a)&255
   elif f==2: cur[i]=(cur[i]+b)&255
   elif f==3: cur[i]=(cur[i]+((a+b)//2))&255
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
    cur[i]=(cur[i]+pr)&255
  rows.append(cur); prev=cur
 return w,h,bpp,rows

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def main():
 inp,secret,out=sys.argv[1:]; w,h,bpp,rows=readpng(inp); payload=struct.pack('>I',len(secret))+secret.encode(); bits=[(x>>(7-i))&1 for x in payload for i in range(8)]
 inds=list(range(w*h*bpp)); random.Random(731942).shuffle(inds)
 flat=bytearray().join(rows)
 for j,bit in enumerate(bits): k=inds[j]; flat[k]=(flat[k]&254)|bit
 raw=b''.join(b'\0'+flat[y*w*bpp:(y+1)*w*bpp] for y in range(h))
 png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if bpp==3 else 6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 open(out,'wb').write(png)
main()
