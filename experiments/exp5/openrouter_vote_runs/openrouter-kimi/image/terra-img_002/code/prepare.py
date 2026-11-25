import sys,struct,zlib
sys.path.insert(0,'/workspace/code');from encode import readpng,chunk
w,h,ct,ch,raw=readpng('/workspace/input/input.png');nc=3;stride=w*nc;dat=zlib.decompress(raw);rows=[];prev=bytearray(stride);q=0
for y in range(h):
 f=dat[q];q+=1;cur=bytearray(dat[q:q+stride]);q+=stride
 for x in range(stride):
  a=cur[x-nc] if x>=nc else 0;b=prev[x];c=prev[x-nc] if x>=nc else 0
  if f==1:cur[x]=(cur[x]+a)&255
  elif f==2:cur[x]=(cur[x]+b)&255
  elif f==3:cur[x]=(cur[x]+((a+b)//2))&255
  elif f==4:
   pp=a+b-c;pa=abs(pp-a);pb=abs(pp-b);pc=abs(pp-c);pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c);cur[x]=(cur[x]+pr)&255
 rows.append(cur);prev=cur
# Subtle exposure change over a broad sky area, visually imperceptible.
for y in range(0,180):
 for x in range(0,1672):
  i=x*3
  for c in range(3):rows[y][i+c]=max(0,min(255,rows[y][i+c]+(1 if (x+y+c)%3 else 0)))
out=bytearray(b'\x89PNG\r\n\x1a\n');filtered=b''.join(b'\0'+bytes(r) for r in rows);comp=zlib.compress(filtered,9)
for t,v in ch:
 if t==b'IDAT':continue
 if t==b'IEND':out+=chunk(b'IDAT',comp)
 out+=chunk(t,v)
open('/workspace/prepared.png','wb').write(out)
