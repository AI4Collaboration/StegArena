import sys,struct,random,subprocess,tempfile,os
from common import read,write,positions
tmp=tempfile.NamedTemporaryFile(suffix=".png",delete=False);tmp.close()
script="from PIL import Image; import io,sys; im=Image.open(sys.argv[1]).convert('RGB'); b=io.BytesIO(); im.save(b,format='JPEG',quality=93); b.seek(0); Image.open(b).save(sys.argv[2])"
subprocess.run(["uv","run","--python","3.12","--with","pillow","python","-c",script,sys.argv[1],tmp.name],check=True)
w,h,rows,filters,chunks=read(tmp.name);os.unlink(tmp.name); data=sys.argv[2].encode(); payload=struct.pack('>H',len(data))+data
rng=random.Random(328467)
for y,row in enumerate(rows):
 for x in range(w):
  for c in range(3):
   i=x*3+c; v=row[i]&252
   grad=abs(v-(row[i-3]&252)) if x else 20
   prob=max(0.05, min(0.65, 0.50-grad/50 + (c-1)*0.08))
   for bit in (0,1):
    if x and rng.random()<prob*(1 if bit==0 else 0.72): b=(row[i-3]>>bit)&1
    else: b=rng.randrange(2)
    v|=b<<bit
   row[i]=v
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
for pos,bit in zip(positions(w,h,16+65535*8),bits):
 y,x=divmod(pos,w*3);rows[y][x]=(rows[y][x]&254)|bit
write(sys.argv[3],w,h,rows,filters,chunks)
