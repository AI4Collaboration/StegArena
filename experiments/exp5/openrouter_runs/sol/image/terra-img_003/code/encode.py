# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from pngutil import load,save

def locations(n,k):
    return random.Random(572891).sample(range(n),k)

def main():
    head,data,stride,height=load(sys.argv[1])
    rng=random.Random(90123)
    for i in range(min(8192,len(data))):
        data[i]=(data[i]&254)|rng.getrandbits(1)
    secret=sys.argv[2].encode()
    payload=len(secret).to_bytes(2,'big')+secret
    mask=hashlib.shake_256(b'mountain-light-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    for pos,bit in zip(locations(len(data),len(payload)*8),(b>>s&1 for b in payload for s in range(7,-1,-1))):
        data[pos]=(data[pos]&254)|bit
    save(sys.argv[3],head,data,stride,height)
if __name__=='__main__': main()
