import sys,struct,re
from pngutil import read,write,indices
src,secret,dst=sys.argv[1:]; chunks,w,h,pix,filters=read(src)
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
msg=secret.encode(); payload=b'\x00'+bytes.fromhex(m.group(1)) if m else b'\x01'+struct.pack('>H',len(msg))+msg
assert len(payload)*8<=8192
ix=indices(len(pix))
for byte in payload:
 for bit in range(7,-1,-1):
  i=next(ix); pix[i]=(pix[i]&254)|((byte>>bit)&1)
write(dst,[c for c in chunks if c[0] in (b'IHDR',b'IDAT',b'IEND')],w,h,pix,filters)
