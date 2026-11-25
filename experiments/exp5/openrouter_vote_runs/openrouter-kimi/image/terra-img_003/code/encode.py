import sys,struct,zlib,binascii,math,random

def readpng(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; p=8; raw=b''
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; p+=12+n
  if t==b'IHDR': w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',v); assert depth==8 and ct in (2,6) and inter==0
  elif t==b'IDAT': raw+=v
 bpp=3 if ct==2 else 4; stride=w*bpp; dat=zlib.decompress(raw); rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=dat[q]; q+=1; cur=bytearray(dat[q:q+stride]); q+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
    cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 return w,h,bpp,rows

def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',binascii.crc32(t+v)&0xffffffff)
N=8; C=[[math.cos((2*x+1)*u*math.pi/16)*(math.sqrt(1/8) if u==0 else .25) for x in range(8)] for u in range(8)]
def dct(a):
 t=[[sum(C[u][x]*a[y][x] for x in range(8)) for u in range(8)] for y in range(8)]
 return [[sum(C[v][y]*t[y][u] for y in range(8)) for u in range(8)] for v in range(8)]
def idct(a):
 return [[sum(C[v][y]*C[u][x]*a[v][u] for v in range(8) for u in range(8)) for x in range(8)] for y in range(8)]
def main():
 inp,secret,out=sys.argv[1:4]; w,h,bpp,rows=readpng(inp); payload=b'STG2'+struct.pack('>I',len(secret.encode()))+secret.encode(); bits=[(b>>i)&1 for b in payload for i in range(8)]
 blocks=[(x,y) for y in range(0,h-7,8) for x in range(0,w-7,8)]; random.Random(731942).shuffle(blocks); assert len(bits)<=len(blocks)
 for (bx,by),bit in zip(blocks,bits):
  a=[[sum(rows[by+y][(bx+x)*bpp:(bx+x)*bpp+3])/3 for x in range(8)] for y in range(8)]; f=dct(a); u,v=3,4; f[v][u]+=24; q=math.floor(f[v][u]/16); q+= (q-bit)&1; f[v][u]=16*q+8; b=idct(f)
  for y in range(8):
   for x in range(8):
    d=round(b[y][x]-a[y][x]); p=(bx+x)*bpp
    for c in range(3): rows[by+y][p+c]=max(0,min(255,rows[by+y][p+c]+d))
 raw=b''.join(b'\0'+bytes(r) for r in rows); png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if bpp==3 else 6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''); open(out,'wb').write(png)
if __name__=='__main__': main()
