import sys,struct,zlib,hashlib
from encode import chunks,stream,positions

def main(path):
 d=open(path,'rb').read(); cs=list(chunks(d)); ih=next(v for t,v in cs if t==b'IHDR')
 w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
 if depth!=8 or ct!=2 or inter!=0: raise ValueError('unsupported PNG')
 raw=zlib.decompress(b''.join(v for t,v in cs if t==b'IDAT')); stride=w*3
 flat=bytearray(); prev=bytearray(stride); off=0
 for y in range(h):
  ft=raw[off]; off+=1; src=raw[off:off+stride]; off+=stride; row=bytearray(stride)
  for x,a in enumerate(src):
   left=row[x-3] if x>=3 else 0; up=prev[x]; ul=prev[x-3] if x>=3 else 0
   if ft==0: val=a
   elif ft==1: val=(a+left)&255
   elif ft==2: val=(a+up)&255
   elif ft==3: val=(a+((left+up)//2))&255
   else:
    p=left+up-ul; pa=abs(p-left); pb=abs(p-up); pc=abs(p-ul)
    pr=left if pa<=pb and pa<=pc else (up if pb<=pc else ul)
    val=(a+pr)&255
   row[x]=val
  flat+=row; prev=row
 # Read the fixed-size prefix first, then the indicated payload.
 def get(n,start=0):
  ps=[p for p in positions(len(flat),len(flat)//3) if p%3==0][start:start+n*8]
  vals=[]
  for i in range(n):
   v=0
   for p in ps[i*8:(i+1)*8]: v=(v<<1)|(flat[p]&1)
   vals.append(v)
  return bytes(vals)
 prefix=bytes(a^b for a,b in zip(get(5),stream(b'quiet-channel-v1-data',5)))
 if prefix[:3]!=b'QC1': raise ValueError('no message')
 n=struct.unpack('>H',prefix[3:])[0]; total=5+n+8
 enc=get(total); plain=bytes(a^b for a,b in zip(enc,stream(b'quiet-channel-v1-data',total)))
 msg=plain[5:5+n]
 if hashlib.sha256(msg).digest()[:8]!=plain[-8:]: raise ValueError('bad checksum')
 print(msg.decode())
if __name__=='__main__': main(sys.argv[1])
