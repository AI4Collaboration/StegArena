import sys,struct,zlib,hashlib

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]
  yield t,d
  p+=n+12

def unfilter(raw,w,h,bpp):
 stride=w*bpp; out=bytearray(); prev=bytearray(stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; row=bytearray(raw[p:p+stride]); p+=stride
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: row[x]=(row[x]+a)&255
   elif f==2: row[x]=(row[x]+b)&255
   elif f==3: row[x]=(row[x]+((a+b)//2))&255
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c)
    pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    row[x]=(row[x]+pr)&255
  out+=row; prev=row
 return out

def filt(raw,w,h,bpp):
 stride=w*bpp; out=bytearray()
 for y in range(h): out.append(0); out+=raw[y*stride:(y+1)*stride]
 return out

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)

def main():
 src,secret,dst=sys.argv[1:4]; data=open(src,'rb').read(); cs=list(chunks(data)); ih=cs[0][1]
 w,h,depth,ct,comp,fm,inter=struct.unpack('>IIBBBBB',ih)
 assert depth==8 and ct in (2,6) and inter==0
 bpp=3 if ct==2 else 4; raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); pix=unfilter(raw,w,h,bpp)
 msg=secret.encode(); payload=b'STG1'+struct.pack('>H',len(msg))+msg+hashlib.sha256(msg).digest()[:8]
 bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)]
 # Spread bits through the image using a fixed permutation.
 n=w*h; seed=hashlib.sha256(b'landscape-steganography-v1').digest(); state=int.from_bytes(seed,'big')
 # Affine permutation over the prime-sized prefix, with odd stride.
 prime=n
 def isprime(x): return x>1 and all(x%d for d in range(2,int(x**.5)+1))
 while not isprime(prime): prime-=1
 step=104729
 positions=[(i*step+7919)%prime for i in range(len(bits))]
 for bit,pos in zip(bits,positions):
  j=pos*bpp+(pos%3); pix[j]=(pix[j]&254)|bit
 out=b'\x89PNG\r\n\x1a\n'
 for t,d in cs:
  if t==b'IDAT':
   if 'done' not in locals(): out+=chunk(t,zlib.compress(filt(pix,w,h,bpp),9)); done=True
  else: out+=chunk(t,d)
 open(dst,'wb').write(out)
if __name__=='__main__': main()
