import sys,struct
from common import unpack_png,save_png,positions
src,secret,dst=sys.argv[1:]; payload=secret.encode(); frame=struct.pack('>H',len(payload))+payload
cs,rows,fs=unpack_png(open(src,'rb').read()); width=len(rows[0])
for i,p in enumerate(positions(rows,len(frame)*8)):
 y,x=divmod(p,width); rows[y][x]=(rows[y][x]&254)|((frame[i//8]>>(7-i%8))&1)
open(dst,'wb').write(save_png(cs,rows,fs))
