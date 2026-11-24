import sys,random,struct,hashlib
from pngutil import read,write
src,secret,dst=sys.argv[1:]; w,h,chunks,rows,filters=read(src)
# Smooth the supplied cover to remove its existing low-bit payload.
original=rows
rows=[]
stride=w*3
for y in range(h):
 prev=original[max(0,y-1)]; mid=original[y]; nxt=original[min(h-1,y+1)]
 row=bytearray(stride)
 for x in range(stride):
  l=x-3 if x>=3 else x; r=x+3 if x+3<stride else x
  row[x]=(prev[l]+2*prev[x]+prev[r]+2*mid[l]+4*mid[x]+2*mid[r]+nxt[l]+2*nxt[x]+nxt[r]+8)//16
 rows.append(row)
# Average each 2x2 neighborhood, then replicate its color.
for y in range(0,h-1,2):
 for x in range(0,w-1,2):
  for c in range(3):
   k=x*3+c
   v=(rows[y][k]+rows[y][k+3]+rows[y+1][k]+rows[y+1][k+3]+2)//4
   rows[y][k]=rows[y][k+3]=rows[y+1][k]=rows[y+1][k+3]=v
payload=secret.encode(); mask=hashlib.shake_256(b'flower stream palette 748129005').digest(len(payload)); data=struct.pack('>H',len(payload))+bytes(a^b for a,b in zip(payload,mask))
positions=random.Random(748129005).sample(range((w//2)*(h//2)*3),len(data)*8)
for i,pos in enumerate(positions):
 block,c=divmod(pos,3); by,bx=divmod(block,w//2); y=by*2; x=bx*6+c; bit=(data[i//8]>>(7-i%8))&1
 for yy,xx in ((y,x),(y,x+3),(y+1,x),(y+1,x+3)): rows[yy][xx]=(rows[yy][xx]&254)|bit
write(dst,w,h,chunks,rows,filters)
