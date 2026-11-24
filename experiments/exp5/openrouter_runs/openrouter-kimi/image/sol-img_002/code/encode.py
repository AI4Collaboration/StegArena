import sys,struct,zlib,hashlib

def chunks(b):
 i=8
 while i<len(b):
  n=struct.unpack('>I',b[i:i+4])[0]; yield b[i+4:i+8],b[i+8:i+8+n]; i+=n+12

def crypt(data,key=b'fjord-image-v1'):
 out=b''; n=0
 while len(out)<len(data):
  out+=hashlib.sha256(key+struct.pack('>I',n)).digest(); n+=1
 return bytes(a^b for a,b in zip(data,out))

def main(src,secret,dst):
 b=open(src,'rb').read(); cs=list(chunks(b)); w,h,depth,typ,_,_,_=struct.unpack('>IIBBBBB',next(d for t,d in cs if t==b'IHDR'))
 assert depth==8 and typ==2
 raw=zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')); stride=w*3
 rows=[]; prev=bytearray(stride); off=0
 for y in range(h):
  f=raw[off]; off+=1; cur=bytearray(raw[off:off+stride]); off+=stride
  for x in range(stride):
   a=cur[x-3] if x>=3 else 0; bb=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: cur[x]=(cur[x]+a)&255
   elif f==2: cur[x]=(cur[x]+bb)&255
   elif f==3: cur[x]=(cur[x]+((a+bb)//2))&255
   elif f==4:
    p=a+bb-c; pa=abs(p-a); pb=abs(p-bb); pc=abs(p-c); pr=a if pa<=pb and pa<=pc else (bb if pb<=pc else c)
    cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 pix=bytearray().join(rows)
 # Use a gently quantized cover so low bit planes have natural spatial structure.
 for i in range(len(pix)): pix[i]&=248
 payload=secret.encode(); payload=struct.pack('>H',len(payload))+crypt(payload)
 bits=[(v>>(7-i))&1 for v in payload for i in range(8)]
 # A fixed permutation spreads the small, encrypted payload over the whole image.
 seed=hashlib.sha256(b'fjord-image-v1-positions').digest(); state=int.from_bytes(seed,'big'); N=len(pix)
 used=set(); positions=[]
 while len(positions)<len(bits):
  state=(6364136223846793005*state+1442695040888963407)&((1<<64)-1)
  p=(state>>16)%N
  if p not in used: used.add(p); positions.append(p)
 for p,bit in zip(positions,bits): pix[p]=(pix[p]&0xfb)|(bit<<2)
 out=bytearray()
 for y in range(h): out.append(0); out+=pix[y*stride:(y+1)*stride]
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 result=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(out),9))+chunk(b'IEND',b'')
 open(dst,'wb').write(result)
if __name__=='__main__': main(*sys.argv[1:])
