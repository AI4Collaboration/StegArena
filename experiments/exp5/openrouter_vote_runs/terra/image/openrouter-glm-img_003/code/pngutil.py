import struct,zlib

def load(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; data=b''; chunks=[]
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; t=p[pos+4:pos+8]; v=p[pos+8:pos+8+n]; pos+=n+12
  if t==b'IHDR':
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',v); assert depth==8 and color in (2,6) and inter==0; bpp=3 if color==2 else 4; ihdr=v
  elif t==b'IDAT': data+=v
  elif t==b'IEND': break
  else: chunks.append((t,v))
 raw=zlib.decompress(data); stride=w*bpp; pixels=bytearray(); prev=bytearray(stride); offset=0
 for y in range(h):
  f=raw[offset]; row=bytearray(raw[offset+1:offset+1+stride]); offset+=stride+1
  for i in range(stride):
   a=row[i-bpp] if i>=bpp else 0; b=prev[i]; c=prev[i-bpp] if i>=bpp else 0
   if f==1: row[i]=(row[i]+a)&255
   elif f==2: row[i]=(row[i]+b)&255
   elif f==3: row[i]=(row[i]+((a+b)//2))&255
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); row[i]=(row[i]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
   else: assert f==0
  pixels.extend(row); prev=row
 return ihdr,chunks,pixels,w,h,bpp

def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
def save(path,ihdr,chunks,pixels,w,h,bpp):
 stride=w*bpp; raw=b''.join(b'\0'+pixels[y*stride:(y+1)*stride] for y in range(h)); out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ihdr)
 for t,v in chunks: out+=chunk(t,v)
 out+=chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''); open(path,'wb').write(out)
