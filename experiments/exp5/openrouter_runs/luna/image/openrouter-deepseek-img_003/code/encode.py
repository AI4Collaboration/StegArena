import sys,struct,zlib,random

def chunks(d):
 i=8
 while i<len(d):
  n=int.from_bytes(d[i:i+4],'big');yield d[i+4:i+8],d[i+8:i+8+n];i+=n+12

def enc(src,msg,dst):
 b=open(src,'rb').read(); w,h,dep,ct,cm,fm,im=struct.unpack('>IIBBBBB',b[16:29]); assert dep==8 and ct==2
 dat=b''.join(v for t,v in chunks(b) if t==b'IDAT'); raw=zlib.decompress(dat); stride=w*3
 rows=[]; prev=bytearray(stride);pos=0
 for y in range(h):
  ft=raw[pos];pos+=1;scan=bytearray(raw[pos:pos+stride]);pos+=stride
  # unfilter
  for x in range(stride):
   a=scan[x-3] if x>=3 else 0; up=prev[x]; ul=prev[x-3] if x>=3 else 0
   if ft==1: scan[x]=(scan[x]+a)&255
   elif ft==2: scan[x]=(scan[x]+up)&255
   elif ft==3: scan[x]=(scan[x]+((a+up)//2))&255
   elif ft==4:
    p=a+up-ul;pa=abs(p-a);pb=abs(p-up);pc=abs(p-ul);pr=a if pa<=pb and pa<=pc else up if pb<=pc else ul;scan[x]=(scan[x]+pr)&255
  rows.append(scan);prev=scan
 payload=len(msg.encode()).to_bytes(2,'big')+msg.encode(); bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)]
 # fixed spread positions among color samples
 positions=range(len(bits))
 for q,bit in zip(positions,bits): rows[q//stride][q%stride]=(rows[q//stride][q%stride]&254)|bit
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',b[16:29])+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r for r in rows),6))+chunk(b'IEND',b'')
 open(dst,'wb').write(out)
enc(*sys.argv[1:])
