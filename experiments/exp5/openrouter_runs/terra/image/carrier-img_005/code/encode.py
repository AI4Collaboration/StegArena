import sys,struct
from common import read,write,positions
src,secret,dest=sys.argv[1:]; payload=secret.encode(); data=struct.pack('>H',len(payload))+payload
chunks,w,h,filters,pixels=read(src)
for i,p in enumerate(positions(len(pixels),len(data)*8)):
 bit=(data[i//8]>>(7-i%8))&1; pixels[p]=(pixels[p]&254)|bit
write(dest,chunks,w,h,filters,pixels)
