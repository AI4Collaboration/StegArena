import sys,struct,zlib
p=open(sys.argv[1],'rb').read();i=8; ds=[]; w=h=0
while i<len(p):
 n=struct.unpack('>I',p[i:i+4])[0];t=p[i+4:i+8];d=p[i+8:i+8+n];i+=12+n
 if t==b'IHDR':w,h=struct.unpack('>II',d[:8])
 if t==b'IDAT':ds.append(d)
r=zlib.decompress(b''.join(ds)); stride=w*3; pos=0;prev=bytearray(stride);bits=[]
for y in range(h):
 f=r[pos];pos+=1;b=bytearray(r[pos:pos+stride]);pos+=stride
 for x in range(stride):
  a=b[x-3] if x>=3 else 0;up=prev[x];ul=prev[x-3] if x>=3 else 0
  if f==1:b[x]=(b[x]+a)&255
  elif f==2:b[x]=(b[x]+up)&255
  elif f==3:b[x]=(b[x]+(a+up)//2)&255
  elif f==4:
   q=a+up-ul;pa=abs(q-a);pb=abs(q-up);pc=abs(q-ul);pr=a if pa<=pb and pa<=pc else up if pb<=pc else ul;b[x]=(b[x]+pr)&255
 prev=b
 for x in range(w):bits.append(str(b[x*3+2]&1))
def get(n):
 s=''.join(bits[:n]);del bits[:n];return bytes(int(s[k:k+8],2) for k in range(0,n,8))
n=struct.unpack('>H',get(16))[0];print(get(n*8).decode())
