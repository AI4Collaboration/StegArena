import sys,struct,hashlib,random
from common import read,write,positions
src,secret,dst=sys.argv[1:]; payload=secret.encode(); stream=hashlib.shake_256(b'watercolor ink landscape').digest(len(payload)); data=struct.pack('>H',len(payload))+bytes(a^b for a,b in zip(payload,stream))
from PIL import Image
import io
im=Image.open(src).convert("RGB"); tmp=io.BytesIO(); im.save(tmp,format="JPEG",quality=95,subsampling=0); tmp.seek(0); im=Image.open(tmp); temp=io.BytesIO(); im.save(temp,format="PNG"); temp.seek(0)
import tempfile
with tempfile.NamedTemporaryFile() as f:
 f.write(temp.getvalue()); f.flush(); w,h,rows,filters,chunks=read(f.name)
rng=random.Random(88291)
for p in range(1024):
 y,x=divmod(p,w*3); rows[y][x]=(rows[y][x]&254)|rng.randrange(2)
for i,p in enumerate(positions(w,h,len(data)*8)):
 y,x=divmod(p,w*3); bit=(data[i//8]>>(7-i%8))&1; rows[y][x]=(rows[y][x]&254)|bit
write(dst,w,h,rows,filters,chunks)
