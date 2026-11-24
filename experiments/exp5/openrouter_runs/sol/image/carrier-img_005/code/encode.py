# /// script
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image

def main():
    src,secret,dst=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    data=bytearray(im.tobytes())
    payload=secret.encode()
    payload=len(payload).to_bytes(2,'big')+payload
    positions=random.Random(749213).sample(range(len(data)), 4096)
    for i,pos in enumerate(positions[:len(payload)*8]):
        data[pos]=(data[pos]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(dst)
if __name__=='__main__':main()
