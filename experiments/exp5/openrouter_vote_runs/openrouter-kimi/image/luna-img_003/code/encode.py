#!/usr/bin/env python3
import sys,struct,zlib,binascii

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c
def main():
 inp,secret,out=sys.argv[1:4]; data=open(inp,'rb').read(); p=8; ids=[]; pre=[]; ih=None
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]; p+=n+12
  if t==b'IHDR': ih=d
  if t==b'IDAT': ids.append(d)
  elif t!=b'IEND': pre.append((t,d))
 w,h,depth,ct,_,_,inter=struct.unpack('>IIBBBBB',ih); assert depth==8 and ct in (2,6) and inter==0
 bpp=3 if ct==2 else 4; stride=w*bpp; raw=zlib.decompress(b''.join(ids)); rows=[]; prev=bytearray(stride); q=0
 for y in range(h):
  ft=raw[q]; q+=1; src=raw[q:q+stride]; q+=stride; row=bytearray(stride)
  for x,v in enumerate(src):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[ft]; row[x]=(v+pred)&255
  rows.append(row); prev=row
 msg=secret.encode(); payload=b'STGW'+struct.pack('>H',len(msg))+msg; bits=[(v>>(7-i))&1 for v in payload for i in range(8)]; bits=[0]*100+bits; assert len(bits)<=h
 positions=[(i*h)//len(bits) for i in range(len(bits))]; rowbits={pos:bit for pos,bit in zip(positions,bits)}
 output=bytearray(); prev=bytes(stride)
 for y,row in enumerate(rows):
  ft=rowbits.get(y,0); output.append(ft)
  for x,v in enumerate(row):
   a=row[x-bpp] if x>=bpp else 0
   output.append((v-a)&255 if ft else v)
  prev=row
 result=data[:8]+b''.join(chunk(t,d) for t,d in pre)+chunk(b'IDAT',zlib.compress(bytes(output),9))+chunk(b'IEND',b'')
 open(out,'wb').write(result)
if __name__=='__main__': main()
