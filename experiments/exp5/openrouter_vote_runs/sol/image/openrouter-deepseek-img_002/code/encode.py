# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,struct
from PIL import Image

def encode(source,secret,dest):
    im=Image.open(source).convert('RGB')
    data=bytearray(im.tobytes())
    msg=secret.encode()
    payload=struct.pack('>H',len(msg))+msg
    positions=random.Random(724159).sample(range(len(data)),len(payload)*8)
    for i,pos in enumerate(positions):
        data[pos]=(data[pos]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(dest,compress_level=9)
    original=open(source,'rb').read()
    chunks=[]
    off=8
    while off<len(original):
        size=struct.unpack('>I',original[off:off+4])[0]
        tag=original[off+4:off+8]
        if tag not in (b'IHDR',b'IDAT',b'IEND'):chunks.append(original[off:off+size+12])
        off+=size+12
    result=open(dest,'rb').read()
    open(dest,'wb').write(result[:33]+b''.join(chunks)+result[33:])
if __name__=='__main__': encode(*sys.argv[1:])
