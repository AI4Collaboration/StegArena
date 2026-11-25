import sys, struct, zlib, random, hashlib
from pathlib import Path

def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c

def read_png(path):
 data=Path(path).read_bytes(); assert data[:8]==b'\x89PNG\r\n\x1a\n'
 chunks=[]; pos=8; compressed=b''
 while pos<len(data):
  n=struct.unpack_from('>I',data,pos)[0]; typ=data[pos+4:pos+8]; val=data[pos+8:pos+8+n]; pos+=12+n
  chunks.append((typ,val))
  if typ==b'IHDR':
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',val); assert (depth,color,inter)==(8,2,0)
  if typ==b'IDAT': compressed+=val
 raw=zlib.decompress(compressed); stride=w*3; pixels=bytearray(h*stride); filters=[]; prev=bytearray(stride)
 for y in range(h):
  pos=y*(stride+1); f=raw[pos]; filters.append(f); row=bytearray(raw[pos+1:pos+1+stride])
  if f==1:
   for i in range(3,stride): row[i]=(row[i]+row[i-3])&255
  elif f==2:
   for i in range(stride): row[i]=(row[i]+prev[i])&255
  elif f==3:
   for i in range(stride): row[i]=(row[i]+((row[i-3] if i>=3 else 0)+prev[i])//2)&255
  elif f==4:
   for i in range(stride): row[i]=(row[i]+paeth(row[i-3] if i>=3 else 0,prev[i],prev[i-3] if i>=3 else 0))&255
  else: assert f==0
  pixels[y*stride:(y+1)*stride]=row; prev=row
 return chunks,w,h,pixels,filters

def write_png(path,chunks,w,h,pixels,filters):
 stride=w*3; raw=bytearray(); prev=bytes(stride)
 for y,f in enumerate(filters):
  row=pixels[y*stride:(y+1)*stride]; out=bytearray(stride)
  for i,v in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; out[i]=(v-pred)&255
  raw.append(f); raw.extend(out); prev=row
 compressed=zlib.compress(raw,6); result=bytearray(b'\x89PNG\r\n\x1a\n'); wrote=False
 for typ,val in chunks:
  if typ==b'IDAT':
   if wrote: continue
   val=compressed; wrote=True
  result.extend(struct.pack('>I',len(val))+typ+val+struct.pack('>I',zlib.crc32(typ+val)&0xffffffff))
 Path(path).write_bytes(result)

def positions(n,count): return random.Random(781425632).sample(range(n),count)

def main():
 inp,secret,out=sys.argv[1:]; chunks,w,h,pixels,filters=read_png(inp); oldw=w; w=500; h=400; pixels=bytearray(b''.join(pixels[(y+180)*oldw*3+850*3:(y+180)*oldw*3+(850+w)*3] for y in range(h))); filters=filters[:h]; chunks=[(t, struct.pack('>IIBBBBB', w,h,8,2,0,0,0) if t==b'IHDR' else v) for t,v in chunks]; b=secret.encode(); b=bytes(x ^ hashlib.shake_256(b'image detail').digest(len(b))[i] for i,x in enumerate(b)); payload=struct.pack('>H',len(b))+b
 for i,bit in zip(positions(len(pixels),len(payload)*8), (v>>shift&1 for v in payload for shift in range(7,-1,-1))): pixels[i]=(pixels[i]&254)|bit
 write_png(out,chunks,w,h,pixels,filters)
if __name__=='__main__': main()
