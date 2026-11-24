import sys,struct,zlib,random
b=open(sys.argv[1],'rb').read();p=8;ch=[]
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0];t=b[p+4:p+8];d=b[p+8:p+8+n];ch.append((t,d));p+=12+n
w,h,bd,ct,_,_,inter=struct.unpack('>IIBBBBB',next(d for t,d in ch if t==b'IHDR'));c=3 if ct==2 else 4;s=w*c;raw=zlib.decompress(b''.join(d for t,d in ch if t==b'IDAT'));rows=[];p=0;prev=bytearray(s)
def pa(a,b,c):
 q=a+b-c;return min((a,0),(b,1),(c,2),key=lambda z:abs(q-z[0]))[0]
for y in range(h):
 ft=raw[p];p+=1;r=bytearray(raw[p:p+s]);p+=s
 for x in range(s):
  a=r[x-c] if x>=c else 0;bb=prev[x];cc=prev[x-c] if x>=c else 0
  if ft==1:r[x]=(r[x]+a)&255
  elif ft==2:r[x]=(r[x]+bb)&255
  elif ft==3:r[x]=(r[x]+(a+bb)//2)&255
  elif ft==4:r[x]=(r[x]+pa(a,bb,cc))&255
 rows.append(r);prev=r
slots=[y*s+x for y in range(h) for x in range(w*c) if ct==2 or x%4!=3];random.Random(0x71a5).shuffle(slots)
bits=[]
for v in range(4):bits.extend((rows[slots[v*8+i]//s][slots[v*8+i]%s]&1) for i in range(8))
n=0
for z in bits:n=(n<<1)|z
bits=[]
for j in range(n):
 v=0
 for i in range(8):
  k=4*8+j*8+i;v=(v<<1)|(rows[slots[k]//s][slots[k]%s]&1)
 print('',end='')
 bits.append(v)
sys.stdout.buffer.write(bytes(bits))
