import sys,struct,zlib,hashlib

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; yield data[p+4:p+8],data[p+8:p+8+n]; p+=n+12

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

def main():
 data=open(sys.argv[1],'rb').read(); cs=list(chunks(data)); w,h,depth,ct,comp,fm,inter=struct.unpack('>IIBBBBB',cs[0][1]); bpp=3 if ct==2 else 4
 pix=unfilter(zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')),w,h,bpp); n=w*h; prime=n
 def isp(x): return x>1 and all(x%d for d in range(2,int(x**.5)+1))
 while not isp(prime): prime-=1
 def get(k): return bytes((pix[((i*104729+7919)%prime)*bpp+(((i*104729+7919)%prime)%3)]&1)<<(7-j) for i in range(k*8,(k+1)*8) for j in [7-i%8])
 # Simpler bit assembly, matching encoder order.
 def readbytes(k):
  out=bytearray()
  for q in range(k):
   v=0
   for j in range(8):
    pos=((q*8+j)*104729+7919)%prime; v=(v<<1)|(pix[pos*bpp+pos%3]&1)
   out.append(v)
  return bytes(out)
 head=readbytes(6); assert head[:4]==b'STG1'; size=struct.unpack('>H',head[4:])[0]; payload=readbytes(14+size); msg=payload[6:6+size]
 assert hashlib.sha256(msg).digest()[:8]==payload[6+size:]
 sys.stdout.write(msg.decode())
if __name__=='__main__': main()
