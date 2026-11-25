# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,struct,zlib,binascii,io
from PIL import Image

def main():
    source,secret,dest=sys.argv[1:]
    im=Image.open(source).convert('RGB')
    data=bytearray(im.tobytes())
    payload=secret.encode()
    payload=struct.pack('>H',len(payload))+payload
    positions=random.Random(8271503).sample(range(len(data)),len(payload)*8)
    for i,p in enumerate(positions):
        data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(dest)
if __name__=='__main__':main()
