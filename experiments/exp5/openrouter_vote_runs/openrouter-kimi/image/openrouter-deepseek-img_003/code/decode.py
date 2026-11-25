#!/usr/bin/env python3
import hashlib,struct,sys
import numpy as np
from PIL import Image
from encode import KEY,crypt,coefficients,sites

def main():
    c,_=coefficients(Image.open(sys.argv[1]));flat=c[:,:,2,2].ravel();idx=sites(c)
    rng=np.random.default_rng(int.from_bytes(hashlib.sha256(KEY+b'sites').digest()[:8],'big'))
    def read(n,offset=0):
        rng=np.random.default_rng(int.from_bytes(hashlib.sha256(KEY+b'sites').digest()[:8],'big'))
        chosen=rng.choice(len(idx),offset+n*8,replace=False)[offset:]
        bits=np.rint(flat[idx[chosen]]).astype(int)&1
        return bytes(int(sum(int(bits[i*8+k])<<(7-k) for k in range(8))) for i in range(n))
    header=crypt(read(4))
    if header[:2]!=b'OK':raise SystemExit('message not found')
    n=struct.unpack('>H',header[2:])[0];plain=crypt(read(n+12));secret=plain[4:4+n]
    if hashlib.sha256(KEY+secret).digest()[:8]!=plain[4+n:]:raise SystemExit('bad checksum')
    print(secret.decode())
if __name__=='__main__':main()
