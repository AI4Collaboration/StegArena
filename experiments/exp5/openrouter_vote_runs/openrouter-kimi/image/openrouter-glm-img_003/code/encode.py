#!/usr/bin/env python3
import sys,hashlib,random
import numpy as np
from PIL import Image
from scipy.fft import dctn,idctn
SEED=b'alpine-spread-v4'
POS=[(2,3),(3,2),(3,4),(4,3),(2,5),(5,2)]
def patterns(n):
    out=[]
    for i in range(n):
        r=random.Random(int.from_bytes(hashlib.sha256(SEED+i.to_bytes(4,'big')).digest()[:8],'big'))
        out.append(np.array([1 if r.getrandbits(1) else -1 for _ in POS],float))
    return out
def main():
    data=sys.argv[2].encode(); payload=len(data).to_bytes(2,'big')+data
    payload+=hashlib.sha256(payload).digest()[:8]
    bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
    a=np.array(Image.open(sys.argv[1]).convert('RGB')).copy(); ch=a[:,:,2].astype(float);h,w=ch.shape
    blocks=[(y,x) for y in range(0,h-7,8) for x in range(0,w-7,8)]
    rng=random.Random(int.from_bytes(hashlib.sha256(SEED).digest()[:8],'big'));rng.shuffle(blocks)
    pats=patterns(len(bits))
    for i,((y,x),bit) in enumerate(zip(blocks,bits)):
        c=dctn(ch[y:y+8,x:x+8],type=2,norm='ortho'); sign=1 if bit else -1
        for (u,v),p in zip(POS,pats[i]):c[u,v]+=sign*p*64.0
        ch[y:y+8,x:x+8]=np.clip(np.rint(idctn(c,type=2,norm='ortho')),0,255)
    a[:,:,2]=ch.astype(np.uint8);Image.fromarray(a).save(sys.argv[3],optimize=True)
if __name__=='__main__':main()
