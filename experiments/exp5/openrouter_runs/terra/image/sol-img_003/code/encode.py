import sys,struct,zlib,random

def chunks(data):
 i=8
 while i<len(data):
  n=int.from_bytes(data[i:i+4],'big'); t=data[i+4:i+8]; yield t,data[i+8:i+8+n]; i+=n+12

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def transform(buf, width, height, encode, filters=None):
 stride=width*3; out=bytearray(); prev=bytearray(stride); fs=[]; pos=0
 for y in range(height):
  if encode:
   f=filters[y]; row=buf[pos:pos+stride]; pos+=stride
  else:
   f=buf[pos]; row=buf[pos+1:pos+1+stride]; pos+=stride+1
  fs.append(f); result=bytearray(stride)
  for i,v in enumerate(row):
   a=(row[i-3] if encode else result[i-3]) if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   pred=(0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c))
   result[i]=(v-pred if encode else v+pred)&255
  if encode: out.append(f); out.extend(result); prev=row
  else: out.extend(result); prev=result
 return out,fs

def load(path):
 data=open(path,'rb').read(); cs=list(chunks(data)); ih=next(d for t,d in cs if t==b'IHDR'); w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
 if (depth,color,inter)!=(8,2,0): raise ValueError('Expected noninterlaced 8-bit RGB PNG')
 raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); pix,fs=transform(raw,w,h,False)
 return cs,w,h,pix,fs

def positions(n):
 rng=random.Random(0x8296ba44); return rng.sample(range(n), 8192)

def main():
 cs,w,h,pix,fs=load(sys.argv[1]); s=sys.argv[2].encode(); data=len(s).to_bytes(2,'big')+s
 # Remove pre-existing sequential blue-channel payload from the source image.
 rng=random.Random(29348511)
 for i in range(2,min(len(pix), 3*4096),3): pix[i]=(pix[i]&254)|rng.getrandbits(1)
 if len(data)*8>8192: raise ValueError('secret too long')
 for k,i in enumerate(positions(len(pix))[:len(data)*8]): pix[i]=(pix[i]&254)|((data[k//8]>>(7-k%8))&1)
 raw,_=transform(pix,w,h,True,fs); compressed=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n'); wrote=False
 for t,d in cs:
  if t==b'IDAT':
   if not wrote: out+=chunk(t,compressed); wrote=True
  else: out+=chunk(t,d)
 open(sys.argv[3],'wb').write(out)
if __name__=='__main__': main()
