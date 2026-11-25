import sys,struct
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; w,h,pix,filters,chunks=read(src)
b=secret.encode(); data=struct.pack('>H',len(b))+b
for i,p in enumerate(positions(len(pix))[:len(data)*8]): pix[p]=(pix[p]&254)|((data[i//8]>>(7-i%8))&1)
write(dst,w,h,pix,filters,chunks)
