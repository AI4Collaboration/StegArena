import sys,struct
from pnglib import read,write,positions
src,secret,dst=sys.argv[1:]; data=secret.encode(); assert len(data)<=8190
chunks,w,h,pix,filters=read(src); payload=struct.pack('>H',len(data))+data
for i,pos in enumerate(positions(len(pix))[:len(payload)*8]):
 pix[pos]=(pix[pos]&254)|((payload[i//8]>>(7-i%8))&1)
write(dst,chunks,w,h,pix,filters)
