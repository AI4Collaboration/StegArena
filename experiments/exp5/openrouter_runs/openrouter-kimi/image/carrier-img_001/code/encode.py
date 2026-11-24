import sys,struct,zlib,hashlib

def chunks(d):
 i=8
 while i<len(d):
  n=struct.unpack('>I',d[i:i+4])[0]; t=d[i+4:i+8]; v=d[i+8:i+8+n]
  yield t,v
  i+=n+12

def stream(seed,n):
 out=b''; c=0
 while len(out)<n:
  out+=hashlib.sha256(seed+c.to_bytes(4,'big')).digest(); c+=1
 return out[:n]

def positions(total,n):
 # Deterministic, widely dispersed channel selection without replacement.
 seed=b'quiet-channel-v1-positions'; out=[]; used=set(); c=0
 while len(out)<n:
  b=hashlib.sha256(seed+c.to_bytes(4,'big')).digest(); c+=1
  for j in range(0,32,8):
   p=int.from_bytes(b[j:j+8],'big')%total
   if p not in used: used.add(p); out.append(p)
   if len(out)==n: return out

def main(inp,secret,out):
 d=open(inp,'rb').read(); cs=list(chunks(d)); ih=next(v for t,v in cs if t==b'IHDR')
 w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',ih)
 if depth!=8 or ct!=2 or inter!=0: raise ValueError('requires non-interlaced 8-bit RGB PNG')
 raw=zlib.decompress(b''.join(v for t,v in cs if t==b'IDAT')); stride=w*3
 rows=[]; prev=bytearray(stride); off=0
 for y in range(h):
  ft=raw[off]; off+=1; src=raw[off:off+stride]; off+=stride; row=bytearray(stride)
  for x,a in enumerate(src):
   left=row[x-3] if x>=3 else 0; up=prev[x]; ul=prev[x-3] if x>=3 else 0
   if ft==0: val=a
   elif ft==1: val=(a+left)&255
   elif ft==2: val=(a+up)&255
   elif ft==3: val=(a+((left+up)//2))&255
   elif ft==4:
    p=left+up-ul; pa=abs(p-left); pb=abs(p-up); pc=abs(p-ul)
    pr=left if pa<=pb and pa<=pc else (up if pb<=pc else ul)
    val=(a+pr)&255
   else: raise ValueError('bad filter')
   row[x]=val
  rows.append(row); prev=row
 msg=secret.encode(); plain=b'QC1'+struct.pack('>H',len(msg))+msg+hashlib.sha256(msg).digest()[:8]
 payload=bytes(a^b for a,b in zip(plain,stream(b'quiet-channel-v1-data',len(plain))))
 bits=[(v>>(7-i))&1 for v in payload for i in range(8)]
 flat=bytearray().join(rows)
 red_positions=[p for p in positions(len(flat),len(flat)//3) if p%3==0]
 for i,(p,bit) in enumerate(zip(red_positions,bits)):
  if (flat[p]&1)!=bit:
   direction=1 if hashlib.sha256(b'quiet-channel-v1-step'+i.to_bytes(4,'big')).digest()[0]&1 else -1
   if flat[p]==0: direction=1
   elif flat[p]==255: direction=-1
   flat[p]=(flat[p]+direction)&255
 scan=b''.join(b'\0'+flat[y*stride:(y+1)*stride] for y in range(h))
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 result=d[:8]+chunk(b'IHDR',ih)+chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b'')
 open(out,'wb').write(result)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3])
