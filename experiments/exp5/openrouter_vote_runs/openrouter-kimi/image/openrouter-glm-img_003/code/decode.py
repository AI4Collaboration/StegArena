#!/usr/bin/env python3
import sys,hashlib,random
import numpy as np
from PIL import Image
from scipy.fft import dctn
SEED=b'alpine-spread-v4';POS=[(2,3),(3,2),(3,4),(4,3),(2,5),(5,2)]
def pattern(i):
    r=random.Random(int.from_bytes(hashlib.sha256(SEED+i.to_bytes(4,'big')).digest()[:8],'big'))
    return np.array([1 if r.getrandbits(1) else -1 for _ in POS],float)
def main():
    a=np.array(Image.open(sys.argv[1]).convert('RGB'))[:,:,2].astype(float);h,w=a.shape
    blocks=[(y,x) for y in range(0,h-7,8) for x in range(0,w-7,8)]
    rng=random.Random(int.from_bytes(hashlib.sha256(SEED).digest()[:8],'big'));rng.shuffle(blocks)
    def bit(i):
        y,x=blocks[i];c=dctn(a[y:y+8,x:x+8],type=2,norm='ortho')
        return int(sum(c[u,v]*p for (u,v),p in zip(POS,pattern(i)))>0)
    length=0
    for i in range(16):length=(length<<1)|bit(i)
    bits=[bit(i) for i in range(16+length*8+64)];raw=bytearray()
    for i in range(0,len(bits),8):
        v=0
        for b in bits[i:i+8]:v=(v<<1)|b
        raw.append(v)
    msg=bytes(raw[2:2+length])
    if bytes(raw[2+length:])!=hashlib.sha256(bytes(raw[:2+length])).digest()[:8]:raise SystemExit('invalid message')
    sys.stdout.write(msg.decode())
if __name__=='__main__':main()
