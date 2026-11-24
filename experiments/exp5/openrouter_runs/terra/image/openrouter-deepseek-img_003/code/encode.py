import sys,struct
from codec import read,write,indices
src,secret,dst=sys.argv[1:]; msg=secret.encode(); payload=struct.pack('>H',len(msg))+msg
chunks,rows,filters=read(src); width=len(rows[0]); bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
for idx,bit in zip(indices(rows,len(bits)),bits):
 y,x=divmod(idx,width); rows[y][x]=(rows[y][x]&254)|bit
write(dst,chunks,rows,filters)
