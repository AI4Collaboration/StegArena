import sys,struct,zlib,hashlib,math

def chunks(d):
 i=8
 while i<len(d):
  n=struct.unpack('>I',d[i:i+4])[0]; t=d[i+4:i+8]; v=d[i+8:i+8+n]
  yield t,v
  i+=n+12

def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c

def main(src,secret,out):
 d=open(src,'rb').read(); cs=list(chunks(d)); ih=cs[0][1]
 w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
 if depth!=8 or ct not in (2,6) or inter: raise ValueError('requires noninterlaced 8-bit RGB/RGBA PNG')
 bpp=3 if ct==2 else 4; stride=w*bpp
 raw=zlib.decompress(b''.join(v for t,v in cs if t==b'IDAT'))
 rows=[]; prev=bytearray(stride); off=0; filters=[]
 for y in range(h):
  ft=raw[off]; filters.append(ft); cur=bytearray(raw[off+1:off+1+stride]); off+=stride+1
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if ft==1: cur[x]=(cur[x]+a)&255
   elif ft==2: cur[x]=(cur[x]+b)&255
   elif ft==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif ft==4: cur[x]=(cur[x]+paeth(a,b,c))&255
   elif ft!=0: raise ValueError('bad filter')
  rows.append(cur); prev=cur
 pix=bytearray().join(rows); n=len(pix)
 # Neutralize the source's sequential LSB text without whitening the channel.
 for q in range(min(n, 20000)):
  if pix[q]&1: pix[q] = pix[q]-1 if pix[q] else 1
 msg=secret.encode(); data=struct.pack('>H',len(msg))+msg
 bits=[(v>>(7-j))&1 for v in data for j in range(8)]
 seed=hashlib.sha256(b'quiet-watercolor-v1').digest(); pos=int.from_bytes(seed[:8],'big')%n; step=int.from_bytes(seed[8:16],'big')%n|1
 while math.gcd(step,n)!=1: step+=2
 used=set()
 for k,bit in enumerate(bits):
  while pos in used or pix[pos] < 3 or pix[pos] > 252: pos=(pos+step)%n
  used.add(pos)
  if (pix[pos]>>1)&1 != bit:
   delta=2 if ((pos+k)&1) else -2
   if pix[pos]+delta<3 or pix[pos]+delta>252: delta=-delta
   pix[pos]=(pix[pos]+delta)&255
  pos=(pos+step)%n
 outraw=bytearray(); off=0
 for y,ft in enumerate(filters):
  cur=pix[off:off+stride]; prev=pix[off-stride:off] if y else bytes(stride); enc=bytearray(stride)
  for x,v in enumerate(cur):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   pr=0 if ft==0 else a if ft==1 else b if ft==2 else (a+b)//2 if ft==3 else paeth(a,b,c)
   enc[x]=(v-pr)&255
  outraw.append(ft); outraw+=enc; off+=stride
 compdata=zlib.compress(bytes(outraw),9)
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 result=bytearray(d[:8])
 for t,v in cs:
  if t==b'IDAT':
   if not any(tt==b'IDAT' for tt,vv in cs[:cs.index((t,v))]): pass
  if t!=b'IDAT' and t!=b'IEND': result+=chunk(t,v)
 result+=chunk(b'IDAT',bytes(compdata))+chunk(b'IEND',b'')
 open(out,'wb').write(result)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
