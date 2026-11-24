# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib,os
from PIL import Image

def positions(n,k):
    return random.Random(7813042981).sample(range(n),k)

def main():
    im=Image.open(sys.argv[1]).convert('RGB')
    data=bytearray(im.tobytes())
    noise=os.urandom(len(data))
    for i in range(len(data)): data[i]=(data[i]&254)|(noise[i]&1)
    s=sys.argv[2].encode()
    payload=len(s).to_bytes(2,'big')+s
    mask=hashlib.shake_256(b'waterfall-colour-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    for i,p in enumerate(positions(len(data),len(payload)*8)):
        data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(sys.argv[3])
if __name__=='__main__':main()
