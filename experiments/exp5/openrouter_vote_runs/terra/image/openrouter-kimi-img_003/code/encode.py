import sys,struct
from common import load,save,positions
src,secret,dst=sys.argv[1:]; msg=secret.encode(); payload=struct.pack('>I',len(msg))+msg
w,h,chunks,filters,pixels=load(src)
for i,bit in zip(positions(len(pixels),len(payload)*8),((b>>j)&1 for b in payload for j in range(7,-1,-1))): pixels[i]=(pixels[i]&254)|bit
save(dst,w,h,chunks,filters,pixels)
