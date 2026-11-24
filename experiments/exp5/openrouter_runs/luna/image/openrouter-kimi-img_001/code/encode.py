import sys, random, struct
from PIL import Image

def bits(data):
    return [(b >> i) & 1 for b in data for i in range(7,-1,-1)]

def main():
    src, secret, out=sys.argv[1:4]
    im=Image.open(src).convert('RGB')
    raw=bytearray(im.tobytes())
    payload=secret.encode('utf-8')
    data=struct.pack('>I',len(payload))+payload
    rng=random.Random(0x6f13a9)
    positions=list(range(len(raw))); rng.shuffle(positions)
    for p,b in zip(positions,bits(data)):
        raw[p]=(raw[p]&254)|b
    Image.frombytes('RGB',im.size,bytes(raw)).save(out,format='PNG',optimize=True)
if __name__=='__main__': main()
