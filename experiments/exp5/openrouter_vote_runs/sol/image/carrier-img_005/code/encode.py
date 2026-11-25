# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib,struct,zlib,io
from PIL import Image

def positions(n,k):
    return random.Random(92847115).sample(range(n),k)

def main():
    src,secret,dst=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    pixels=bytearray(im.tobytes())
    payload=secret.encode()
    data=len(payload).to_bytes(2,'big')+payload
    mask=hashlib.shake_256(b'painting-payload-v1').digest(len(data))
    data=bytes(a^b for a,b in zip(data,mask))
    for j,p in enumerate(positions(len(pixels),len(data)*8)):
        pixels[p]=(pixels[p]&254)|((data[j//8]>>(7-j%8))&1)
    Image.frombytes('RGB',im.size,bytes(pixels)).save(dst)
if __name__=='__main__':main()
