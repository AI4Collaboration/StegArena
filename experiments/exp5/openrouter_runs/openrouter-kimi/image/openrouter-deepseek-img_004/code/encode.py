import sys,struct,zlib,binascii,hashlib

def parse(d):
 w=h=ct=None; raw=b''
 o=8
 while o<len(d):
  n=struct.unpack('>I',d[o:o+4])[0]; t=d[o+4:o+8]; v=d[o+8:o+8+n]; o+=n+12
  if t==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',v)
  if t==b'IDAT': raw+=v
 bpp=3 if ct==2 else 4; dat=zlib.decompress(raw); stride=w*bpp; rows=[]; filters=[]; prev=bytearray(stride); p=0
 for y in range(h):
  f=dat[p]; filters.append(f); p+=1; cur=bytearray(dat[p:p+stride]); p+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c; cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 return w,h,bpp,rows,filters

def positions(n,count):
 out=[]; i=0
 while len(out)<count:
  b=hashlib.sha256(b'sparse-v1'+struct.pack('>I',i)).digest()
  for j in range(0,32,4):
   p=int.from_bytes(b[j:j+4],'big')%n
   if p not in out: out.append(p)
   if len(out)==count: break
  i+=1
 return out

def main():
 inp,secret,out=sys.argv[1:4]; d=open(inp,'rb').read(); w,h,bpp,rows,filters=parse(d); payload=b'SP1'+struct.pack('>H',len(secret))+secret.encode(); bits=[(v>>(7-j))&1 for v in payload for j in range(8)]; ps=positions(w*h*3,len(bits))
 for p,b in zip(ps,bits):
  y=p//(w*3); q=p%(w*3); x=q//3*bpp+q%3; rows[y][x]=(rows[y][x]&254)|b
 raw=b''.join(bytes([f])+bytes(r) for f,r in zip(filters,rows)); comp=zlib.compress(raw,9)
 def ch(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',binascii.crc32(t+v)&0xffffffff)
 o=8; outd=d[:8]
 while o<len(d):
  n=struct.unpack('>I',d[o:o+4])[0]; t=d[o+4:o+8]; v=d[o+8:o+8+n]; o+=n+12
  if t==b'IDAT':
   if b'IDAT' not in outd[8:]: outd+=ch(t,comp)
  else: outd+=ch(t,v)
 open(out,'wb').write(outd)
main()
