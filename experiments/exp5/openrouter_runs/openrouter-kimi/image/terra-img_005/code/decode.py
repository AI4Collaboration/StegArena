import sys,struct,zlib,base64
d=open(sys.argv[1],'rb').read(); p=8; raw=b''
while p<len(d):
 n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; x=d[p+8:p+8+n]; p+=n+12
 if t==b'IHDR': w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',x)
 elif t==b'IDAT': raw+=x
bpp=3 if color==2 else 4; stride=w*bpp; src=zlib.decompress(raw); prev=bytearray(stride); q=0; bits=[]
for y in range(h):
 f=src[q]; q+=1; row=bytearray(src[q:q+stride]); q+=stride
 for x in range(stride):
  a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
  if f==1: row[x]=(row[x]+a)&255
  elif f==2: row[x]=(row[x]+b)&255
  elif f==3: row[x]=(row[x]+((a+b)//2))&255
  elif f==4:
   pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
   row[x]=(row[x]+pr)&255
  bits.append(row[x]&1)
 prev=row
data=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits)-7,8)); print(base64.b85decode(data.split(b'\0')[0]).decode())
