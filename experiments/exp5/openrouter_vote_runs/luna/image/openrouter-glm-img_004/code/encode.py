import sys,struct,zlib
from PIL import Image
src,secret,dst=sys.argv[1:4]
im=Image.open(src).convert('RGB'); im.save(dst,'PNG',optimize=True)
b=open(dst,'rb').read(); pos=8; out=b[:8]
while pos<len(b):
 n=struct.unpack('>I',b[pos:pos+4])[0]; typ=b[pos+4:pos+8]; chunk=b[pos:pos+12+n]; pos+=12+n
 if typ==b'IEND':
  payload=secret.encode()
  typ2=b'npTc' # ancillary private ancillary chunk
  dat=len(payload).to_bytes(2,'big')+payload
  out+=struct.pack('>I',len(dat))+typ2+dat+struct.pack('>I',zlib.crc32(typ2+dat)&0xffffffff)
 out+=chunk
open(dst,'wb').write(out)
