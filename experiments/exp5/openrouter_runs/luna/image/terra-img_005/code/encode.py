import sys, hashlib, random
from PIL import Image

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input secret output')
    src, secret, dst=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    raw=secret.encode()
    data=len(raw).to_bytes(4,'big')+raw
    bits=[(b >> i)&1 for b in data for i in range(7,-1,-1)]
    pix=im.load(); w,h=im.size; n=w*h*3
    if len(bits)>n: raise ValueError('message too large')
    # Affine permutation over carrier indices, avoiding recognizable contiguous LSB changes.
    a=104729
    while __import__('math').gcd(a,n)!=1: a+=1
    offset=271828 % n
    for i,bit in enumerate(bits):
        pos=(a*i+offset)%n
        p,c=divmod(pos,3); x,y=p%w,p//w
        q=list(pix[x,y]); q[c]=(q[c]&0xfe)|bit; pix[x,y]=tuple(q)
    im.save(dst,format='PNG',optimize=True)
if __name__=='__main__': main()
