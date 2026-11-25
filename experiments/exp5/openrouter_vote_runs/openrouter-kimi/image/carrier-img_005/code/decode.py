import sys,struct,hashlib
sys.path.insert(0,'/workspace/code'); from encode import readpng,pattern
w,h,bpp,p=readpng(sys.argv[1]); size=32; cols=w//size
def bits(n):
 vals=[]
 for i in range(n):
  tx=(i%cols)*size; ty=(i//cols)*size; pn=pattern(i); score=0; k=0
  for y in range(ty,ty+size):
   for x in range(tx,tx+size): score+=p[(y*w+x)*bpp+1]*pn[k]; k+=1
  vals.append(1 if score>0 else 0)
 return vals
v=bits(48); hdr=bytes(sum(v[i+j]<<(7-j) for j in range(8)) for i in range(0,48,8)); assert hdr[:4]==b'STG2'; length=struct.unpack('>H',hdr[4:6])[0]
v+=bits((length+8)*8)[0:] if False else []
# Decode remaining tiles, continuing at tile 48.
for i in range(48,(6+length+8)*8):
 tx=(i%cols)*size; ty=(i//cols)*size; pn=pattern(i); score=0; k=0
 for y in range(ty,ty+size):
  for x in range(tx,tx+size): score+=p[(y*w+x)*bpp+1]*pn[k]; k+=1
 v.append(1 if score>0 else 0)
data=bytes(sum(v[i+j]<<(7-j) for j in range(8)) for i in range(0,len(v),8)); msg=data[6:6+length]
assert hashlib.sha256(msg).digest()[:8]==data[6+length:14+length]; print(msg.decode())
