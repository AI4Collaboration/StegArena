#!/usr/bin/env python3
import sys,struct,zlib
from PIL import Image
src,secret,dst=sys.argv[1:4]
# Preserve the original image exactly; store payload in a valid ancillary PNG text chunk.
b=secret.encode()
im=Image.open(src); im.save(dst,format='PNG')
data=b'stream_note\x00'+b
chunk=b'tEXt'+data
chunk=struct.pack('>I',len(data))+chunk+struct.pack('>I',zlib.crc32(chunk)&0xffffffff)
p=open(dst,'rb').read(); pos=p.rfind(b'IEND')-4
open(dst,'wb').write(p[:pos]+chunk+p[pos:])
