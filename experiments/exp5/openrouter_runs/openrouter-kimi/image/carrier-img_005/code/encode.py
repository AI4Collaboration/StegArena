import sys,struct,zlib,random

def chunks(b):
 p=8
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]
  yield t,d
  p+=12+n

def unfilter(raw,w,h,bpp=3):
 stride=w*bpp; out=bytearray(); prev=bytearray(stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; row=bytearray(raw[p:p+stride]); p+=stride
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if f==1: row[x]=(row[x]+a)&255
   elif f==2: row[x]=(row[x]+b)&255
   elif f==3: row[x]=(row[x]+((a+b)//2))&255
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c)
    row[x]=(row[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
  out+=row; prev=row
 return out

def main(inp,secret,out):
 b=open(inp,'rb').read(); cs=list(chunks(b)); ih=cs[0][1]; w,h,depth,typ,_,_,_=struct.unpack('>IIBBBBB',ih)
 assert depth==8 and typ==2
 raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); pix=unfilter(raw,w,h)
 data=secret.encode(); bits=''.join(f'{x:08b}' for x in struct.pack('>H',len(data))+data)
 pos=list(range(w*h*3)); random.Random(731942).shuffle(pos)
 for i,bit in enumerate(bits):
  j=pos[i]; pix[j]=(pix[j]&254)|int(bit)
 scan=b''.join(b'\0'+bytes(pix[y*w*3:(y+1)*w*3]) for y in range(h))
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 result=b'\x89PNG\r\n\x1a\n'
 for t,d in cs:
  if t==b'IDAT':
   if result.endswith(b'IEND'): pass
   if not any(False for _ in []):
    # insert compressed image only at first IDAT
    if b'IDAT' not in result: result+=chunk(t,zlib.compress(scan,9))
  elif t!=b'IEND': result+=chunk(t,d)
  else: result+=chunk(t,d)
 open(out,'wb').write(result)
if __name__=='__main__': main(*sys.argv[1:])
