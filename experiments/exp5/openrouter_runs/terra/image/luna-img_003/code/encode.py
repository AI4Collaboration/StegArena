import sys
from common import read_png,write_png,indices
src,secret,dst=sys.argv[1:]; w,h,pix,chunks=read_png(src); data=secret.encode(); assert len(data)<1000
payload=len(data).to_bytes(2,'big')+data; it=indices(len(pix))
for v in payload:
 for shift in range(7,-1,-1):
  i=next(it); pix[i]=(pix[i]&254)|((v>>shift)&1)
write_png(dst,w,h,pix,chunks)
