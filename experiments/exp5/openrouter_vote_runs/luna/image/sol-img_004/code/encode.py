import sys, struct, zlib, random

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; typ=data[p+4:p+8]; c=data[p+8:p+8+n]; yield typ,c; p+=12+n

def main():
 src,msg,out=sys.argv[1:4]; d=open(src,'rb').read(); cs=list(chunks(d)); ihdr=next(c for t,c in cs if t==b'IHDR'); w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ihdr)
 raw=zlib.decompress(b''.join(c for t,c in cs if t==b'IDAT'))
 if depth!=8 or ct not in (2,6) or inter: raise Exception('unsupported PNG')
 bpp=3 if ct==2 else 4; stride=w*bpp; rows=[]; prev=bytearray(stride); pos=0
 for y in range(h):
  ft=raw[pos]; pos+=1; scan=bytearray(raw[pos:pos+stride]);pos+=stride
  # unfilter
  for x in range(stride):
   a=scan[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if ft==1: scan[x]=(scan[x]+a)&255
   elif ft==2: scan[x]=(scan[x]+b)&255
   elif ft==3: scan[x]=(scan[x]+((a+b)//2))&255
   elif ft==4:
    p=a+b-c; pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);pr=a if pa<=pb and pa<=pc else b if pb<=pc else c;scan[x]=(scan[x]+pr)&255
   elif ft!=0: raise Exception('filter')
  rows.append(scan);prev=scan
 payload=b'MSG1'+struct.pack('>I',len(msg.encode()))+msg.encode(); bits=[(x>>i)&1 for x in payload for i in range(7,-1,-1)]
 pix=[(y*stride+x) for y in range(h) for x in range(stride) if x%bpp<3]; random.Random(739184).shuffle(pix)
 if len(bits)>len(pix): raise Exception('not enough capacity')
 for p,bit in zip(pix,bits): rows[p//stride][p%stride]=(rows[p//stride][p%stride]&254)|bit
 outraw=b''.join(b'\0'+r for r in rows); compd=zlib.compress(outraw,9)
 result=b'\x89PNG\r\n\x1a\n'
 for t,c in cs:
  if t==b'IDAT':
   if compd: result+=struct.pack('>I',len(compd))+b'IDAT'+compd+struct.pack('>I',zlib.crc32(b'IDAT'+compd)&0xffffffff);compd=None
  else: result+=struct.pack('>I',len(c))+t+c+struct.pack('>I',zlib.crc32(t+c)&0xffffffff)
 open(out,'wb').write(result)
if __name__=='__main__':main()
