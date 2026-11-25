import sys,struct,zlib

def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
def main():
 inp,secret,out=sys.argv[1:4]; data=open(inp,'rb').read(); p=8; ids=b''
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; v=data[p+8:p+8+n]; p+=n+12
  if t==b'IHDR': w,h=struct.unpack('>II',v[:8])
  elif t==b'IDAT': ids+=v
 raw=zlib.decompress(ids); stride=w*3; rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
  for x in range(stride):
   a=cur[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c); cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 # Exact palette: every source RGB triplet is represented without approximation.
 palette=[]; lookup={}; indexed=bytearray()
 for row in rows:
  for x in range(0,stride,3):
   rgb=bytes(row[x:x+3]); idx=lookup.get(rgb)
   if idx is None:
    idx=len(palette); assert idx<256; lookup[rgb]=idx; palette.append(rgb)
   indexed.append(idx)
 body=b'PAL1'+secret.encode(); bits=[(b>>(7-j))&1 for b in body for j in range(8)]; assert len(bits)<=len(palette)
 for i,bit in enumerate(bits):
  rgb=bytearray(palette[i]); rgb[2]=(rgb[2]&254)|bit; palette[i]=bytes(rgb)
 # Rebuild indices after palette LSB changes.
 lookup={rgb:i for i,rgb in enumerate(palette)}; indexed=bytearray()
 for row in rows:
  for x in range(0,stride,3): indexed.append(lookup[bytes(row[x:x+3])])
 scan=b''.join(b'\0'+indexed[y*w:(y+1)*w] for y in range(h))
 png=data[:8]+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,3,0,0,0))+chunk(b'PLTE',b''.join(palette))+chunk(b'IDAT',zlib.compress(scan,6))+chunk(b'IEND',b'')
 open(out,'wb').write(png)
if __name__=='__main__': main()
