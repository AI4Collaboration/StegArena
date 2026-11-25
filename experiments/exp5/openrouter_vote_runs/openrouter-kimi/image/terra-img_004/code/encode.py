import sys,struct,zlib

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]
  yield t,d; p+=12+n

def decode_png(data):
 idat=b''
 for t,d in chunks(data):
  if t==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',d); assert bd==8 and ct in (2,6)
  elif t==b'IDAT': idat+=d
 raw=zlib.decompress(idat); bpp=3 if ct==2 else 4; stride=w*bpp
 rows=[]; prev=bytearray(stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; cur=bytearray(raw[p:p+stride]); p+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+b)&255
   elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
    cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 return w,h,bpp,rows

def main():
 src,secret,dst=sys.argv[1:4]; data=open(src,'rb').read(); w,h,bpp,rows=decode_png(data)
 payload=secret.encode(); bits=''.join(f'{x:08b}' for x in struct.pack('>I',len(payload))+payload)
 assert len(bits)<=h
 filtered=[]
 for y,row in enumerate(rows):
  f=int(bits[y]) if y<len(bits) else 0
  if f==0: out=bytes(row)
  else:
   out=bytes((row[x]-(row[x-bpp] if x>=bpp else 0))&255 for x in range(len(row)))
  filtered.append(bytes([f])+out)
 raw=b''.join(filtered)
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 ihdr=struct.pack('>IIBBBBB',w,h,8,2 if bpp==3 else 6,0,0,0)
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 open(dst,'wb').write(out)
if __name__=='__main__': main()
