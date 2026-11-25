# /// script
# dependencies = ["pillow"]
# ///
import sys, random, struct
from PIL import Image

def positions(n,k):
    return random.Random(6185213).sample(range(n),10000)[:k]

def main():
    src,secret,out=sys.argv[1:]
    im=Image.open(src).convert('RGB'); im=im.resize((1280,720),Image.Resampling.LANCZOS)
    data=bytearray(im.tobytes())
    msg=secret.encode()
    payload=struct.pack('>H',len(msg))+msg
    bits=[(b>>s)&1 for b in payload for s in range(7,-1,-1)]
    for pos,bit in zip(positions(len(data),len(bits)),bits):
        data[pos]=(data[pos]&254)|bit
    Image.frombytes('RGB',im.size,bytes(data)).save(out, compress_level=6)
if __name__=='__main__': main()
