import sys,struct,zlib,random
b=open(sys.argv[1],'rb').read();i=8;ds=[]
while i<len(b):
 n=int.from_bytes(b[i:i+4],'big');t=b[i+4:i+8];d=b[i+8:i+8+n];i+=n+12
 if t==b'IHDR':w,h=struct.unpack('>II',d[:8])
 if t==b'IDAT':ds.append(d)
raw=zlib.decompress(b''.join(ds)); stride=w*3;rows=[];prev=bytearray(stride);p=0
for y in range(h):
 ft=raw[p];p+=1;s=bytearray(raw[p:p+stride]);p+=stride
 for x in range(stride):
  a=s[x-3] if x>=3 else 0;u=prev[x];ul=prev[x-3] if x>=3 else 0
  if ft==1:s[x]=(s[x]+a)&255
  elif ft==2:s[x]=(s[x]+u)&255
  elif ft==3:s[x]=(s[x]+(a+u)//2)&255
  elif ft==4:
   v=a+u-ul;pa=abs(v-a);pb=abs(v-u);pc=abs(v-ul);s[x]=(s[x]+(a if pa<=pb and pa<=pc else u if pb<=pc else ul))&255
 rows.append(s);prev=s
def get(n):
 return [rows[q//stride][q%stride]&1 for q in range(n)]
def val(bits):
 z=0
 for x in bits:z=z*2+x
 return z
ln=val(get(16));bits=get((ln+2)*8);data=bytes(val(bits[i:i+8]) for i in range(0,len(bits),8));print(data[2:].decode())
