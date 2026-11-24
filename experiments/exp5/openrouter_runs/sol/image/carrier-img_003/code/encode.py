import sys,random,struct
from PIL import Image

def main():
    src,secret,dst=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    data=bytearray(im.tobytes())
    payload=secret.encode()
    payload=struct.pack('>H',len(payload))+payload
    indices=random.Random(761309).sample(range(len(data)),len(payload)*8)
    for n,idx in enumerate(indices):
        bit=(payload[n//8]>>(7-n%8))&1
        data[idx]=(data[idx]&254)|bit
    Image.frombytes('RGB',im.size,bytes(data)).save(dst)
if __name__=='__main__': main()
