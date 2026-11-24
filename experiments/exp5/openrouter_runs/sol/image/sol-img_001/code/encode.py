# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image

def positions(n,k):
    return random.Random(63950177).sample(range(n),k)

def main():
    src,secret,out=sys.argv[1:]
    im=Image.open(src).convert('RGB')
    data=bytearray(im.tobytes())
    rng=random.Random(921823)
    for i in range(min(12000,len(data))): data[i]=(data[i]&254)|(data[i+24000]&1)
    payload=secret.encode()
    payload=len(payload).to_bytes(2,'big')+payload
    bits=[(b>>s)&1 for b in payload for s in range(7,-1,-1)]
    # A fixed-size carrier keeps the sampling sequence independent of payload length.
    locs=positions(len(data),8192)
    for p,bit in zip(locs,bits): data[p]=(data[p]&253)|(bit<<1)
    Image.frombytes('RGB',im.size,bytes(data)).save(out)
if __name__=='__main__': main()
