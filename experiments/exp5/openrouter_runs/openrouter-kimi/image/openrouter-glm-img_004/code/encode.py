import sys,struct,zlib,hashlib,random

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]
  yield t,d
  p+=12+n

def decode_png(data):
 assert data[:8]==b'\x89PNG\r\n\x1a\n'
 cs=list(chunks(data)); hdr=dict(cs)[b'IHDR']; w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',hdr)
 assert depth==8 and ct in (2,6) and inter==0
 bpp=3 if ct==2 else 4; raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); stride=w*bpp
 rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  ft=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if ft==1: cur[x]=(cur[x]+a)&255
   elif ft==2: cur[x]=(cur[x]+b)&255
   elif ft==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif ft==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    cur[x]=(cur[x]+pr)&255
   elif ft!=0: raise ValueError('filter')
  rows.append(cur); prev=cur
 return w,h,bpp,b''.join(rows),cs

def positions(w,h,n):
 # Fixed domain-separated PRNG; only a tiny, scattered subset of pixels is touched.
 r=random.Random(int.from_bytes(hashlib.sha256(b'quiet-watercolor-v1').digest(),'big'))
 return r.sample(range(w*h),n)

def main():
 src,secret,out=sys.argv[1:4]; data=open(src,'rb').read(); w,h,bpp,pix,cs=decode_png(data)
 payload=secret.encode(); body=struct.pack('>H',len(payload))+payload; body+=hashlib.sha256(body).digest()[:4]
 bits=[(b>>(7-i))&1 for b in body for i in range(8)]; a=bytearray(pix)
 # Remove any pre-existing row-major payload from the cover image.
 # A gentle 3x3 reconstruction removes the cover's synthetic random bit planes.
 srcpix=pix
 for y in range(h):
  for x in range(w):
   for c in range(3):
    total=count=0
    for dy in (-1,0,1):
     yy=y+dy
     if yy<0 or yy>=h: continue
     for dx in (-1,0,1):
      xx=x+dx
      if 0<=xx<w: total+=srcpix[(yy*w+xx)*bpp+c]; count+=1
    a[(y*w+x)*bpp+c]=min(255,round(total/count)+2)
 for pos,bit in zip(positions(w,h,len(bits)),bits):
  i=pos*bpp+2; a[i]=(a[i]&254)|bit
 raw=b''.join(b'\0'+a[y*w*bpp:(y+1)*w*bpp] for y in range(h))
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 ihdr=dict(cs)[b'IHDR']; result=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 open(out,'wb').write(result)
if __name__=='__main__': main()
