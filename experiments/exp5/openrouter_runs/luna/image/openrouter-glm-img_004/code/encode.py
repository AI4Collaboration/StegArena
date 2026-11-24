import sys,struct,zlib,random
src,secret,dst=sys.argv[1:]
b=open(src,'rb').read(); chunks=[];p=8
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0];t=b[p+4:p+8];d=b[p+8:p+8+n];chunks.append((t,d));p+=n+12
w,h,bd,ct,comp,filt,inter=struct.unpack('>IIBBBBB',next(d for t,d in chunks if t==b'IHDR'))
assert bd==8 and ct in (2,6) and inter==0
channels=3 if ct==2 else 4; stride=w*channels
raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT'))
rows=[];p=0;prev=bytearray(stride)
def paeth(a,b,c):
 q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);return a if pa<=pb and pa<=pc else b if pb<=pc else c
for y in range(h):
 ft=raw[p];p+=1;cur=bytearray(raw[p:p+stride]);p+=stride
 for x in range(stride):
  a=cur[x-channels] if x>=channels else 0;bb=prev[x];c=prev[x-channels] if x>=channels else 0
  if ft==1:cur[x]=(cur[x]+a)&255
  elif ft==2:cur[x]=(cur[x]+bb)&255
  elif ft==3:cur[x]=(cur[x]+((a+bb)//2))&255
  elif ft==4:cur[x]=(cur[x]+paeth(a,bb,c))&255
 rows.append(cur);prev=cur
payload=open(secret,'rb').read(); bits=[]
for v in struct.pack('>I',len(payload))+payload:bits.extend((v>>i)&1 for i in range(7,-1,-1))
# Deterministic permutation over RGB channels only
slots=[y*stride+x for y in range(h) for x in range(w*channels) if ct==6 and x%4!=3 or ct==2]
random.Random(0x71a5).shuffle(slots)
if len(bits)>len(slots):raise ValueError('image too small')
for i,bit in enumerate(bits):
 s=slots[i];y,x=divmod(s,stride);rows[y][x]=(rows[y][x]&254)|bit
newraw=b''.join(b'\0'+bytes(r) for r in rows)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
out=b'\x89PNG\r\n\x1a\n'
for t,d in chunks:
 if t==b'IDAT':
  if not any(x==b'IDAT' for x,_ in chunks[:chunks.index((t,d))]): pass
  # emit once at first IDAT
  if 'done' not in globals():out+=chunk(b'IDAT',zlib.compress(newraw,9));done=1
 elif t!=b'IEND':out+=chunk(t,d)
out+=chunk(b'IEND',b'');open(dst,'wb').write(out)
