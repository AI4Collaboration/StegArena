# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,struct
from PIL import Image

def positions(n,k):
    return random.Random(391057263).sample(range(n), k)

def main():
    im=Image.open(sys.argv[1]).convert('L').convert('RGB').resize((836,470), Image.Resampling.LANCZOS)
    raw=bytearray(im.tobytes())
    msg=sys.argv[2].encode()
    payload=struct.pack('>H',len(msg))+msg
    for j,p in enumerate(positions(len(raw),len(payload)*8)):
        raw[p]=(raw[p]&254)|((payload[j//8]>>(7-j%8))&1)
    Image.frombytes('RGB', im.size, bytes(raw)).save(sys.argv[3], compress_level=9)
if __name__=='__main__':main()
