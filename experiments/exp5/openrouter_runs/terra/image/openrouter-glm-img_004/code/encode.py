import sys,struct,random
from codec import read,save,indexes
inp,secret,out=sys.argv[1:]; cs,w,h,pix,filters=read(inp)
nw,nh=w//2,h//2
new=bytearray(nw*nh*3)
for y in range(nh):
 for x in range(nw):
  for c in range(3):
   i=(2*y*w+2*x)*3+c
   new[(y*nw+x)*3+c]=(pix[i]+pix[i+3]+pix[i+w*3]+pix[i+w*3+3]+2)//4
pix=new; w,h=nw,nh; filters=[1]*h
cs=[(t,struct.pack('>II',w,h)+d[8:] if t==b'IHDR' else d) for t,d in cs]
r=random.Random(98271)
for y in range(0,h,3):
 for x in range(0,w,3):
  vals=[r.randrange(4) for _ in range(3)]
  for yy in range(y,min(y+3,h)):
   for xx in range(x,min(x+3,w)):
    for c in range(3):
     i=(yy*w+xx)*3+c; pix[i]=(pix[i]&252)|vals[c]
data=struct.pack('>H',len(secret.encode()))+secret.encode(); bits=[(b>>i)&1 for b in data for i in range(7,-1,-1)]
for i,bit in zip(indexes(len(pix),len(bits)),bits): pix[i]=(pix[i]&254)|bit
save(out,cs,w,h,pix,filters)
