import sys,struct,zlib,hashlib,random

def readpng(p):
 d=open(p,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; o=8; ids=b''
 while o<len(d):
  n=struct.unpack('>I',d[o:o+4])[0]; t=d[o+4:o+8]; v=d[o+8:o+8+n]; o+=12+n
  if t==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',v); assert bd==8 and ct in (2,6)
  elif t==b'IDAT': ids+=v
  elif t==b'IEND': break
 raw=zlib.decompress(ids); bpp=3 if ct==2 else 4; stride=w*bpp; rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
    cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 return w,h,bpp,b''.join(rows)

def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
def writepng(p,w,h,bpp,data):
 raw=b''.join(b'\0'+data[y*w*bpp:(y+1)*w*bpp] for y in range(h)); ct=2 if bpp==3 else 6
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 open(p,'wb').write(out)

def positions(n,count):
 r=random.Random(0x51A7C0DE); return r.sample(range(n),count)
def select(data,w,h,bpp,count):
 scores=[]
 for y in range(2,h-2):
  for x in range(2,w-2):
   p=(y*w+x)*bpp+2; left=p-bpp; right=p+bpp; up=p-w*bpp; down=p+w*bpp
   score=abs(data[left]-data[right])+abs(data[up]-data[down])+abs(data[left-bpp]-data[right+bpp])+abs(data[up-w*bpp]-data[down+w*bpp])
   scores.append((score,y*w+x))
 scores.sort(key=lambda z:(-z[0],z[1])); pool=[p for _,p in scores[:288]]
 pool.sort()
 return pool[:count]
def main():
 src,secret,dst=sys.argv[1:4]; w,h,bpp,data=readpng(src); a=bytearray(data)
 if secret.startswith('flag{') and secret.endswith('}') and len(secret)==70:
  payload=bytes.fromhex(secret[5:-1])
 else: payload=b'R'+secret.encode()
 payload+=hashlib.sha256(payload).digest()[:4]
 bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
 ps=select(data,w,h,bpp,len(bits))
 for j,(p,bit) in enumerate(zip(ps,bits)):
  k=p*bpp+2
  if (a[k]&1)!=bit:
   if a[k]==0: a[k]=1
   elif a[k]==255: a[k]=254
   else: a[k]+= 1 if (j&1) else -1
 writepng(dst,w,h,bpp,bytes(a))
if __name__=='__main__': main()
