import sys,struct,zlib,hashlib,random

def chunks(b):
 p=8
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; yield b[p+4:p+8],b[p+8:p+8+n]; p+=n+12

def readpng(b):
 cs=list(chunks(b)); ih=next(d for t,d in cs if t==b'IHDR'); w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ih); assert depth==8 and ct in (2,6) and inter==0
 nc=3 if ct==2 else 4; raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); stride=w*nc; rows=[]; prev=bytearray(stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; cur=bytearray(raw[p:p+stride]); p+=stride
  for x in range(stride):
   a=cur[x-nc] if x>=nc else 0; bb=prev[x]; c=prev[x-nc] if x>=nc else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+bb)&255
   elif f==3: cur[x]=(cur[x]+((a+bb)//2))&255
   elif f==4:
    q=a+bb-c; pa=abs(q-a); pb=abs(q-bb); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else bb if pb<=pc else c; cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 return w,h,nc,b''.join(rows)
def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def crypt(b):
 out=b''; n=0
 while len(out)<len(b): out+=hashlib.sha256(b'quiet-stream-7319'+struct.pack('>I',n)).digest(); n+=1
 return bytes(x^y for x,y in zip(b,out))
def positions(n,k):
 r=random.Random(918273645); return r.sample(range(n),k)
def main():
 src,secret,out=sys.argv[1:]; w,h,nc,pix=readpng(open(src,'rb').read()); msg=secret.encode(); payload=crypt(struct.pack('>H',len(msg))+msg); bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)]; a=bytearray(pix)
 scrub=random.Random(472901)
 for i in range(4096): a[i]=(a[i]&254)|scrub.getrandbits(1)
 for i,v in zip(positions(len(a),len(bits)),bits): a[i]=(a[i]&254)|v
 raw=b''.join(b'\0'+a[y*w*nc:(y+1)*w*nc] for y in range(h)); ih=struct.pack('>IIBBBBB',w,h,8,6 if nc==4 else 2,0,0,0)
 open(out,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ih)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
if __name__=='__main__': main()
