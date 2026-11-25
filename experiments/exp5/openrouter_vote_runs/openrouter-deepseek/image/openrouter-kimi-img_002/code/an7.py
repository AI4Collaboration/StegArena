import sys, struct, zlib
sys.path.insert(0,'/workspace/code')
from pnglib import read_png
for f in ('input/input.png','message.png'):
    d=open(f,'rb').read()
    pos=8; idat=bytearray(); chunks=[]
    while pos<len(d):
        ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]
        chunks.append((typ.decode(),ln))
        if typ==b'IDAT': idat+=d[pos+8:pos+8+ln]
        pos+=12+ln
    print(f, len(d), chunks[:5], 'zlib hdr', idat[:2].hex())
