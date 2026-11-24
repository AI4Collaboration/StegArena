import sys,struct,hashlib,random
from pngutil import load,save,positions
inp,secret,out=sys.argv[1:]; payload=secret.encode(); mask=hashlib.shake_256(b'coastal-light-1927').digest(len(payload)); data=struct.pack('>H',len(payload))+bytes(a^b for a,b in zip(payload,mask))
w,h,rows,chunks=load(inp)
rng=random.Random(99104)
for idx in range(2048):
 y,x=divmod(idx,w*3); rows[y][x]=(rows[y][x]&254)|rng.getrandbits(1)
for k,idx in enumerate(positions(w,h,len(data)*8)):
 y,x=divmod(idx,w*3); rows[y][x]=(rows[y][x]&254)|((data[k//8]>>(7-k%8))&1)
save(out,w,h,rows,chunks)
