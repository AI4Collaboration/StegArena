import sys,random,hashlib
from PIL import Image

def main():
    data=Image.open(sys.argv[1]).convert('RGB').tobytes()
    # random.sample has a length-dependent algorithm; use the same long-population path.
    rng=random.Random(719452031)
    positions=rng.sample(range(len(data)),16)
    header=bytearray(2)
    for i,p in enumerate(positions):header[i//8]|=(data[p]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'ochre-dunes-v1').digest(2)
    n=int.from_bytes(bytes(a^b for a,b in zip(header,mask)),'big')
    positions=random.Random(719452031).sample(range(len(data)),(n+2)*8)
    payload=bytearray(n+2)
    for i,p in enumerate(positions):payload[i//8]|=(data[p]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'ochre-dunes-v1').digest(n+2)
    print(bytes(a^b for a,b in zip(payload,mask))[2:].decode())
if __name__=='__main__':main()
