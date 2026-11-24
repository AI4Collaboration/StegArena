#!/usr/bin/env python3
import sys,struct,zlib,hashlib

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]
  yield t,d
  p+=12+n

def pack(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def positions(count,total):
 out=[]; seen=set(); c=0
 while len(out)<count:
  h=hashlib.sha256(b'fjord-2026:'+struct.pack('>I',c)).digest()
  for j in range(0,32,4):
   x=int.from_bytes(h[j:j+4],'big')%total
   if x not in seen: seen.add(x); out.append(x)
   if len(out)==count: break
  c+=1
 return out

def main():
 src,secret,dst=sys.argv[1:4]; raw=open(src,'rb').read(); cs=list(chunks(raw)); ih=next(d for t,d in cs if t==b'IHDR'); w,h,bd,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
 if bd!=8 or ct not in (2,6) or inter: raise ValueError('unsupported PNG')
 bpp=3 if ct==2 else 4; stride=w*bpp; dat=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); rows=[]; prev=bytearray(stride); p=0
 for y in range(h):
  ft=dat[p]; p+=1; scan=bytearray(dat[p:p+stride]); p+=stride; row=bytearray(stride)
  for i,x in enumerate(scan):
   a=row[i-bpp] if i>=bpp else 0; b=prev[i]; c=prev[i-bpp] if i>=bpp else 0
   if ft==0: v=x
   elif ft==1: v=(x+a)&255
   elif ft==2: v=(x+b)&255
   elif ft==3: v=(x+((a+b)//2))&255
   elif ft==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c); v=(x+pr)&255
   else: raise ValueError('filter')
   row[i]=v
  rows.append(row); prev=row
 payload=secret.encode(); msg=struct.pack('>H',len(payload))+payload+hashlib.sha256(payload).digest()[:8]; bits=[(x>>(7-i))&1 for x in msg for i in range(8)]
 for pos,bit in zip(positions(len(bits),w*h),bits):
  y,x=divmod(pos,w); off=x*bpp+2; rows[y][off]=(rows[y][off]&254)|bit
 out=bytearray(b'\x89PNG\r\n\x1a\n')
 for t,d in cs:
  if t==b'IDAT':
   if out.endswith(b''): pass
   continue
  out+=pack(t,d)
  if t==b'IEND': break
  if t==b'IHDR':
   plain=b''.join(b'\0'+bytes(r) for r in rows); out+=pack(b'IDAT',zlib.compress(plain,9))
 open(dst,'wb').write(out)
if __name__=='__main__': main()
