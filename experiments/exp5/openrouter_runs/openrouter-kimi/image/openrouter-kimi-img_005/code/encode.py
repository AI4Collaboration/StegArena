#!/usr/bin/env python3
import sys, hashlib, struct, zlib, random
from PIL import Image

def stream(key, n):
    out=b''; i=0
    while len(out)<n:
        out += hashlib.sha256(key + struct.pack('>I',i)).digest(); i+=1
    return out[:n]

def main():
    src, secret, dst = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    im=Image.open(src).convert('RGB')
    data=struct.pack('>H',len(secret))+secret+struct.pack('>I',zlib.crc32(secret))
    key=b'quiet-dunes-v1'
    data=bytes(a^b for a,b in zip(data,stream(key,len(data))))
    bits=[(b>>(7-j))&1 for b in data for j in range(8)]
    pix=list(im.getdata()); n=len(pix)*3
    rng=random.Random(int.from_bytes(hashlib.sha256(key).digest()[:8],'big'))
    pos=rng.sample(range(n),3*(2+255+4)*8)
    flat=[v for p in pix for v in p]
    noise=stream(b'quiet-dunes-lsb-noise',len(flat))
    flat=[(v&254)|(noise[i]&1) for i,v in enumerate(flat)]
    for k,p in enumerate(pos[:len(bits)*3]): flat[p]=(flat[p]&253)|(bits[k//3]<<1)
    im.putdata([tuple(flat[i:i+3]) for i in range(0,len(flat),3)])
    im.save(dst,optimize=True)
if __name__=='__main__': main()
