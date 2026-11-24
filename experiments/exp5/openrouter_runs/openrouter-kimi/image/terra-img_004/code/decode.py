import sys,struct,zlib,hashlib,math

def main(path):
 d=open(path,'rb').read(); i=8; ids=[]; ih=None
 while i<len(d):
  n=struct.unpack('>I',d[i:i+4])[0]; t=d[i+4:i+8]; v=d[i+8:i+8+n]; i+=n+12
  if t==b'IHDR': ih=v
  if t==b'IDAT': ids.append(v)
 w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ih); bpp=3 if ct==2 else 4; stride=w*bpp
 raw=zlib.decompress(b''.join(ids)); pix=bytearray(); prev=bytearray(stride); off=0
 def paeth(a,b,c):
  p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 for y in range(h):
  ft=raw[off]; cur=bytearray(raw[off+1:off+1+stride]); off+=stride+1
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   pr=0 if ft==0 else a if ft==1 else b if ft==2 else (a+b)//2 if ft==3 else paeth(a,b,c)
   cur[x]=(cur[x]+pr)&255
  pix+=cur; prev=cur
 n=len(pix); seed=hashlib.sha256(b'quiet-watercolor-v1').digest(); pos=int.from_bytes(seed[:8],'big')%n; step=int.from_bytes(seed[8:16],'big')%n|1
 while math.gcd(step,n)!=1: step+=2
 vals=[]; used=set()
 for k in range(16+65535*8):
  while pos in used or pix[pos] < 3 or pix[pos] > 252: pos=(pos+step)%n
  used.add(pos); vals.append((pix[pos]>>1)&1); pos=(pos+step)%n
  if k==15:
   ln=int(''.join(map(str,vals)),2)
   if ln>10000: raise ValueError('no message')
  if k>=15 and len(vals)==16+ln*8: break
 msg=bytes(sum(vals[16+i*8+j]<<(7-j) for j in range(8)) for i in range(ln))
 sys.stdout.write(msg.decode())
if __name__=='__main__': main(sys.argv[1])
