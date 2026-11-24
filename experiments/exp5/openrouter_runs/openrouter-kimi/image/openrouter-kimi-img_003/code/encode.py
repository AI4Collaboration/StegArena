import sys,struct,zlib,hashlib

def readpng(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; p=8; raw=b''
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; p+=12+n
  if t==b'IHDR': w,h,depth,ct,_,_,_=struct.unpack('>IIBBBBB',v); assert depth==8 and ct in (2,6)
  elif t==b'IDAT': raw+=v
  elif t==b'IEND': break
 bpp=3 if ct==2 else 4; stride=w*bpp; dat=zlib.decompress(raw); rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=dat[q]; q+=1; cur=bytearray(dat[q:q+stride]); q+=stride
  for i in range(stride):
   a=cur[i-bpp] if i>=bpp else 0; b=prev[i]; c=prev[i-bpp] if i>=bpp else 0
   if f==1: cur[i]=(cur[i]+a)&255
   elif f==2: cur[i]=(cur[i]+b)&255
   elif f==3: cur[i]=(cur[i]+((a+b)//2))&255
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
    cur[i]=(cur[i]+pr)&255
  rows.append(cur); prev=cur
 return w,h,bpp,b''.join(rows)

def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
def main():
 inp,secret,out=sys.argv[1:]; w,h,bpp,pix=readpng(inp); msg=secret.encode()
 key=hashlib.sha256(b'alpine-2025-key').digest(); payload=bytes(x^key[i%len(key)] for i,x in enumerate(msg)); bits=''.join(f'{x:08b}' for x in payload)
 import random
 rng=random.Random(731942); positions=rng.sample(range(len(pix)),len(bits)); a=bytearray(pix)
 for i,b in zip(positions,bits):
  if ((a[i]>>3)&1)!=int(b): a[i]^=8
 raw=b''.join(b'\0'+bytes(a[y*w*bpp:(y+1)*w*bpp]) for y in range(h)); ct=2 if bpp==3 else 6
 png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''); open(out,'wb').write(png)
if __name__=='__main__': main()
