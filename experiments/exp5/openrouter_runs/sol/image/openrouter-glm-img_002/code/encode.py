# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def positions(n,k):
    return random.Random(471392).sample(range(n),k)

def main():
    src,secret,dst=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    data=bytearray(im.tobytes())
    payload=secret.encode()
    payload=len(payload).to_bytes(2,'big')+payload
    for j,p in enumerate(positions(len(data),len(payload)*8)):
        bit=(payload[j//8]>>(7-j%8))&1
        if data[p]&1!=bit:
            data[p]=data[p]+1 if data[p]==0 else data[p]-1 if data[p]==255 else data[p]+(1 if hashlib.sha256(str(p).encode()).digest()[0]&1 else -1)
    Image.frombytes('RGB',im.size,bytes(data)).save(dst)
if __name__=='__main__':main()
