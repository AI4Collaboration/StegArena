# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,struct
from PIL import Image

def locations(n,count):
    return random.Random(904127).sample(range(n),count)

def main():
    image=Image.open(sys.argv[1]).convert('RGB')
    raw=bytearray(image.tobytes())
    text=sys.argv[2].encode()
    payload=struct.pack('>H',len(text))+text
    for i,idx in enumerate(locations(len(raw),len(payload)*8)):
        bit=(payload[i//8]>>(7-i%8))&1
        raw[idx]=(raw[idx]&254)|bit
    Image.frombytes('RGB',image.size,bytes(raw)).save(sys.argv[3])
if __name__=='__main__':main()
