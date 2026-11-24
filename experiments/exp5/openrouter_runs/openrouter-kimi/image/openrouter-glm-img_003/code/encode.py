import sys,struct,zlib,random,hashlib

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]
  yield t,d
  p+=12+n

def chunk(t,d):
 return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)

def unfilter(raw,w,h,bpp):
 stride=w*bpp; out=bytearray(h*stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; row=raw[p:p+stride]; p+=stride; base=y*stride
  for x,v in enumerate(row):
   a=out[base+x-bpp] if x>=bpp else 0
   b=out[base+x-stride] if y else 0
   c=out[base+x-bpp-stride] if y and x>=bpp else 0
   if f==1: v=(v+a)&255
   elif f==2: v=(v+b)&255
   elif f==3: v=(v+((a+b)//2))&255
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c)
    pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    v=(v+pr)&255
   out[base+x]=v
 return bytes(out)

def stream(n):
 out=b''; i=0
 while len(out)<n:
  out+=hashlib.sha256(b'mountain-stream-2025'+struct.pack('>I',i)).digest(); i+=1
 return out[:n]

def main():
 src,secret,dst=sys.argv[1:4]; data=open(src,'rb').read(); cs=list(chunks(data)); ih=cs[0][1]
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
 if depth!=8 or color!=2 or inter!=0: raise ValueError('requires noninterlaced RGB8 PNG')
 raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); pix=bytearray(unfilter(raw,w,h,3))
 msg=secret.encode(); plain=struct.pack('>H',len(msg))+msg; enc=bytes(a^b for a,b in zip(plain,stream(len(plain))))
 pix=bytearray(v&254 for v in pix)
 bits=[(v>>(7-i))&1 for v in enc for i in range(8)]
 pos=random.Random(0x5A17C9).sample(range(w*h),len(bits))
 for p,b in zip(pos,bits):
  i=p*3+2; pix[i]=(pix[i]&253)|(b<<1)
 scan=b''.join(b'\0'+bytes(pix[y*w*3:(y+1)*w*3]) for y in range(h))
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ih)+chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b'')
 open(dst,'wb').write(out)
main()
