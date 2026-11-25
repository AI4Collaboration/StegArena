import sys,struct,zlib,random
p=sys.argv[1];d=open(p,'rb').read(); pos=8; ids=[]
while pos<len(d):
 n=struct.unpack('>I',d[pos:pos+4])[0];t=d[pos+4:pos+8];c=d[pos+8:pos+8+n];pos+=12+n
 if t==b'IHDR':w,h,depth,ct,co,fi,inter=struct.unpack('>IIBBBBB',c)
 if t==b'IDAT':ids.append(c)
r=zlib.decompress(b''.join(ids));bpp=3 if ct==2 else 4;stride=w*bpp; prev=bytearray(stride);pos=0; pix=[]
for y in range(h):
 ft=r[pos];pos+=1;s=bytearray(r[pos:pos+stride]);pos+=stride
 for x in range(stride):
  a=s[x-bpp] if x>=bpp else 0;b=prev[x];c=prev[x-bpp] if x>=bpp else 0
  if ft==1:s[x]=(s[x]+a)&255
  elif ft==2:s[x]=(s[x]+b)&255
  elif ft==3:s[x]=(s[x]+(a+b)//2)&255
  elif ft==4:
   q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);s[x]=(s[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
 pix.extend(s[x] for x in range(stride) if x%bpp<3);prev=s
indices=list(range(len(pix)));random.Random(739184).shuffle(indices); pix=[pix[i] for i in indices];bits=[x&1 for x in pix]; data=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits)-7,8));n=struct.unpack('>I',data[4:8])[0];print(data[8:8+n].decode())
