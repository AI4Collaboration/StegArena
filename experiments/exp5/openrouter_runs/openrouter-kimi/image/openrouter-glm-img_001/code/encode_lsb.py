import sys,struct,zlib,hashlib,random

def chunks(d):
 p=8
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]
  yield t,v
  p+=12+n

def stream(key,n):
 out=b''; i=0
 while len(out)<n:
  out+=hashlib.sha256(key+struct.pack('>I',i)).digest(); i+=1
 return out[:n]

def main(inp,secret,out):
 d=open(inp,'rb').read(); cs=list(chunks(d)); ih=cs[0][1]
 w,h,bd,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
 assert bd==8 and ct in (2,6) and inter==0
 bpp=3 if ct==2 else 4; stride=w*bpp
 raw=zlib.decompress(b''.join(v for t,v in cs if t==b'IDAT'))
 rows=[]; prev=bytearray(stride); p=0
 for y in range(h):
  ft=raw[p]; p+=1; cur=bytearray(raw[p:p+stride]); p+=stride
  for x in range(stride):
   a=cur[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   if ft==1: cur[x]=(cur[x]+a)&255
   elif ft==2: cur[x]=(cur[x]+b)&255
   elif ft==3: cur[x]=(cur[x]+((a+b)//2))&255
   elif ft==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
    cur[x]=(cur[x]+pr)&255
  rows.append(cur); prev=cur
 msg=secret.encode(); payload=b'SG1'+bytes([len(msg)])+msg
 payload=bytes(a^b for a,b in zip(payload,stream(b'sakura-cover-v1',len(payload))))
 bits=[]
 for x in payload:
  bits += [(x>>(7-i))&1 for i in range(8)]
 rng=random.Random(731942); pos=list(range(w*h*bpp)); rng.shuffle(pos)
 for bit,idx in zip(bits,pos):
  y=idx//stride; x=idx%stride; v=rows[y][x]
  if (v&1)!=bit: rows[y][x]=v+1 if v<255 else v-1
 outraw=b''.join(b'\0'+bytes(r) for r in rows)
 od=d[:8]
 for t,v in cs:
  if t==b'IDAT':
   if od!=d[:8] and False: pass
   continue
  if t==b'IEND':
   z=zlib.compress(outraw,9); od+=struct.pack('>I',len(z))+b'IDAT'+z+struct.pack('>I',zlib.crc32(b'IDAT'+z)&0xffffffff)
  od+=struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 open(out,'wb').write(od)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
