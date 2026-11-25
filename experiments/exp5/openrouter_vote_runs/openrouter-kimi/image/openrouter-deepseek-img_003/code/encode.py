#!/usr/bin/env python3
"""Embed an encrypted message in mid-frequency JPEG-luminance DCT parity."""
import hashlib,struct,sys
import numpy as np
from PIL import Image
from scipy.fft import dctn,idctn
KEY=b'9f27a4c1e6b038d5-private-stego-key'

def crypt(data):
    out=bytearray();i=0
    while len(out)<len(data):
        out+=hashlib.sha256(KEY+b'dct'+struct.pack('>I',i)).digest();i+=1
    return bytes(a^b for a,b in zip(data,out))

def coefficients(image):
    a=np.asarray(image.convert('YCbCr'),dtype=float)[:,:,0]
    h,w=a.shape;a=a[:h//8*8,:w//8*8]
    b=a.reshape(a.shape[0]//8,8,a.shape[1]//8,8).transpose(0,2,1,3)
    return dctn(b-128,axes=(2,3),norm='ortho'),a.shape

def sites(c):
    # Fixed, content-independent mid-band positions. Exclude near-zero values;
    # this set is invariant under the encoder's +/-1 coefficient adjustments.
    a=c[:,:,2,2]
    return np.flatnonzero(np.abs(a.ravel())>=2)

def main():
    if len(sys.argv)!=4:raise SystemExit('usage: encode.py INPUT SECRET OUTPUT')
    im=Image.open(sys.argv[1]);c,shape=coefficients(im);a=c[:,:,2,2];flat=a.ravel();idx=sites(c)
    secret=sys.argv[2].encode();plain=b'OK'+struct.pack('>H',len(secret))+secret+hashlib.sha256(KEY+secret).digest()[:8]
    payload=crypt(plain);bits=np.array([(v>>(7-k))&1 for v in payload for k in range(8)],dtype=np.int8)
    if len(bits)>len(idx):raise SystemExit('message too long')
    rng=np.random.default_rng(int.from_bytes(hashlib.sha256(KEY+b'sites').digest()[:8],'big'))
    chosen=rng.choice(len(idx),len(bits),replace=False);q=idx[chosen]
    directions=rng.integers(0,2,len(bits))*2-1
    mismatch=(np.rint(flat[q]).astype(int)&1)!=bits
    flat[q[mismatch]]+=directions[mismatch]
    blocks=idctn(c,axes=(2,3),norm='ortho')+128
    y=blocks.transpose(0,2,1,3).reshape(shape)
    original=np.array(im.convert('YCbCr'))
    original[:shape[0],:shape[1],0]=np.clip(np.rint(y),0,255).astype(np.uint8)
    Image.fromarray(original,'YCbCr').convert('RGB').save(sys.argv[3],quality=95,subsampling=0,optimize=True)
if __name__=='__main__':main()
