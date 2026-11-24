#!/usr/bin/env python3
import sys,struct,zlib,hashlib

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; yield data[p+4:p+8],data[p+8:p+8+n]; p+=12+n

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
 raw=open(sys.argv[1],'rb').read(); cs=list(chunks(raw)); ih=next(d for t,d in cs if t==b'IHDR'); w,h,bd,ct,_,_,inter=struct.unpack('>IIBBBBB',ih); bpp=3 if ct==2 else 4; stride=w*bpp; dat=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); vals=[]; prev=bytearray(stride); p=0
 for y in range(h):
  ft=dat[p]; p+=1; scan=dat[p:p+stride]; p+=stride; row=bytearray(stride)
  for i,x in enumerate(scan):
   a=row[i-bpp] if i>=bpp else 0; b=prev[i]; c=prev[i-bpp] if i>=bpp else 0
   if ft==0: v=x
   elif ft==1: v=(x+a)&255
   elif ft==2: v=(x+b)&255
   elif ft==3: v=(x+((a+b)//2))&255
   else:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c); v=(x+pr)&255
   row[i]=v
  vals.extend(row[2::bpp]); prev=row
 def getbits(n): return [vals[i]&1 for i in positions(n,w*h)]
 b=getbits(16); n=int(''.join(map(str,b)),2); b=getbits((2+n+8)*8); msg=bytes(sum(b[i+j]<<(7-j) for j in range(8)) for i in range(0,len(b),8)); payload=msg[2:2+n]
 if hashlib.sha256(payload).digest()[:8]!=msg[2+n:]: raise ValueError('invalid message')
 print(payload.decode())
if __name__=='__main__': main()
