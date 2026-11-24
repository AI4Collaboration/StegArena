import sys,struct,zlib,hashlib,random

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; typ=data[p+4:p+8]; body=data[p+8:p+8+n]
  yield typ,body
  p+=12+n

def pixels(data):
 w,h,bd,ct,comp,filt,inter=struct.unpack('>IIBBBBB',next(b for t,b in chunks(data) if t==b'IHDR'))
 assert bd==8 and ct in (2,6) and inter==0
 nc=3 if ct==2 else 4; stride=w*nc; raw=zlib.decompress(b''.join(b for t,b in chunks(data) if t==b'IDAT'))
 out=bytearray(); prev=bytearray(stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; row=bytearray(raw[p:p+stride]); p+=stride
  for x in range(stride):
   a=row[x-nc] if x>=nc else 0; b=prev[x]; c=prev[x-nc] if x>=nc else 0
   if f==1: row[x]=(row[x]+a)&255
   elif f==2: row[x]=(row[x]+b)&255
   elif f==3: row[x]=(row[x]+((a+b)//2))&255
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
    row[x]=(row[x]+pr)&255
   elif f!=0: raise ValueError('filter')
  out+=row; prev=row
 return w,h,nc,out

def save(src,w,h,nc,pix,dst):
 raw=b''.join(b'\0'+bytes(pix[y*w*nc:(y+1)*w*nc]) for y in range(h))
 def chunk(t,b): return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 out=bytearray(src[:8])
 for t,b in chunks(src):
  if t==b'IDAT':
   if out[-12-len(b):-8-len(b)]!=b'IDAT': pass
   # coalesce below
  if t==b'IEND': out+=chunk(b'IDAT',zlib.compress(raw,9))+chunk(t,b)
  elif t!=b'IDAT': out+=chunk(t,b)
 open(dst,'wb').write(out)

def crypt(b):
 out=bytearray(); i=0
 while len(out)<len(b): out+=hashlib.sha256(b'quiet-channel'+struct.pack('>I',i)).digest(); i+=1
 return bytes(x^y for x,y in zip(b,out))

secret=sys.argv[2].encode(); payload=b'QC1'+struct.pack('>H',len(secret))+crypt(secret)+hashlib.sha256(secret).digest()[:8]
bits=[(x>>(7-i))&1 for x in payload for i in range(8)]
data=open(sys.argv[1],'rb').read(); w,h,nc,pix=pixels(data)
pos=list(range(w*h*nc)); rng=random.Random(0x51A7); rng.shuffle(pos)
# Erase any pre-existing sequential LSB message with unbiased noise.
scrub=random.Random(0xC1EA4)
for i in range(min(len(pix),20000)): pix[i]=(pix[i]&254)|scrub.getrandbits(1)
for p,b in zip(pos,bits): pix[p]=(pix[p]&254)|b
save(data,w,h,nc,pix,sys.argv[3])
