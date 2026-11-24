import sys,hashlib
from codec import *
def main():
    src,secret,dst=sys.argv[1:4]; w,h,ct,ch,pix=readpng(src); assert ch>=3; a=bytearray(pix); raw=secret.encode()
    # Normalize suspicious source low-nibble noise in green and blue.
    for i in range(1,len(a),ch): a[i]=(a[i]&240)|((a[i]>>4)&15)
    for i in range(2,len(a),ch): a[i]=(a[i]&240)|((a[i]>>4)&15)
    # Remove any pre-existing sequential red-channel bit-plane content.
    scrub=random.Random(int.from_bytes(hashlib.sha256(SEED+b'scrub').digest(),'big'))
    for i in range(min(65536,w*h)): a[i*ch]=(a[i*ch]&254)|scrub.getrandbits(1)
    payload=b'QP1'+len(raw).to_bytes(2,'big')+raw+hashlib.sha256(raw).digest()[:8]
    payload=bytes(x^y for x,y in zip(payload,stream(len(payload))))
    bits=[(x>>(7-i))&1 for x in payload for i in range(8)]
    for p,b in zip(positions(len(bits),w*h),bits):
        i=p*ch; a[i]=(a[i]&254)|b
    writepng(dst,w,h,ct,bytes(a))
if __name__=='__main__':main()
