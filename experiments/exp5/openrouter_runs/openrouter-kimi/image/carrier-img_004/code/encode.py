import sys, zlib, numpy as np
from PIL import Image
from scipy.fft import dctn, idctn

def bits_of(b):
    return np.unpackbits(np.frombuffer(b,dtype=np.uint8))
if len(sys.argv)!=4: raise SystemExit('usage: encode.py input secret output')
secret=sys.argv[2].encode()
payload=len(secret).to_bytes(2,'big')+secret
payload+=zlib.crc32(payload).to_bytes(4,'big')
bits=bits_of(payload)
orig=np.asarray(Image.open(sys.argv[1]).convert('RGB'),dtype=np.uint8)
im=orig.astype(np.float64)
y=0.299*im[:,:,0]+0.587*im[:,:,1]+0.114*im[:,:,2]
h,w=y.shape; h-=h%8; w-=w%8
blocks=y[:h,:w].reshape(h//8,8,w//8,8).transpose(0,2,1,3)
c=dctn(blocks,axes=(-2,-1),norm='ortho')
# Widely separated mid-frequency coefficients; sign of their difference carries data.
pairs=[((2,3),(3,2)),((1,4),(4,1)),((2,4),(4,2)),((3,4),(4,3))]
capacity=c.shape[0]*c.shape[1]*len(pairs)
if len(bits)>capacity: raise SystemExit('message too large')
strength=18.0
for i,bit in enumerate(bits):
    bi=i//(c.shape[1]*len(pairs)); rem=i%(c.shape[1]*len(pairs)); bj=rem//len(pairs); p=rem%len(pairs)
    a,b=pairs[p]; x=float(c[bi,bj,a[0],a[1]]); z=float(c[bi,bj,b[0],b[1]])
    avg=(x+z)/2
    if bit: x,z=avg+strength/2,avg-strength/2
    else: x,z=avg-strength/2,avg+strength/2
    c[bi,bj,a[0],a[1]]=x; c[bi,bj,b[0],b[1]]=z
out=idctn(c,axes=(-2,-1),norm='ortho').transpose(0,2,1,3).reshape(h,w)
delta=out-y[:h,:w]
im[:h,:w,:]+=delta[:,:,None]
res=np.clip(np.rint(im),0,255).astype(np.uint8)
res=(res & 254) | (orig & 1)
Image.fromarray(res,'RGB').save(sys.argv[3],optimize=True)
