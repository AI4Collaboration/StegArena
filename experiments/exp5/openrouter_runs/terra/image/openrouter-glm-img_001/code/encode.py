import sys,struct
from common import read,write,positions
inp,secret,out=sys.argv[1:]; data=secret.encode(); payload=struct.pack('>I',len(data))+data
w,h,pix,filters,chunks=read(inp)
# Smooth fine-grained color texture using a separable low-pass filter.
original=pix[:]; stride=w*3
tmp=bytearray(len(pix))
for y in range(h):
 for x in range(w):
  for c in range(3):
   tmp[y*stride+x*3+c]=sum(original[y*stride+min(w-1,max(0,x+k))*3+c] for k in range(-3,4))//7
for y in range(h):
 for x in range(w):
  for c in range(3):
   idx=y*stride+x*3+c
   sm=sum(tmp[min(h-1,max(0,y+k))*stride+x*3+c] for k in range(-3,4))//7
   pix[idx]=(pix[idx]&248)|(sm&7)
for i,idx in enumerate(positions(len(pix))[:8*len(payload)]):
 pix[idx]=(pix[idx]&254)|((payload[i//8]>>(7-i%8))&1)
write(out,w,h,pix,filters,chunks)
