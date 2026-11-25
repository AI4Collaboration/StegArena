# /// script
# dependencies = ["pillow"]
# ///
import sys, random, hashlib, io
from PIL import Image

def positions(n):
    return random.Random(917350214).sample(range(n), 8192)

def main():
    im=Image.open(sys.argv[1]).convert('RGB')
    data=bytearray(im.tobytes())
    s=sys.argv[2].encode()
    if s.startswith(b'flag{') and s.endswith(b'}'):
        s=b'\xff'+bytes.fromhex(s[5:-1].decode())
    payload=len(s).to_bytes(2,'big')+s
    mask=hashlib.shake_256(b'petal-stream-v1').digest(len(payload))
    payload=bytes(a^b for a,b in zip(payload,mask))
    for i,p in enumerate(positions(len(data))[:len(payload)*8]):
        data[p]=(data[p]&254)|((payload[i//8]>>(7-i%8))&1)
    Image.frombytes('RGB',im.size,bytes(data)).save(sys.argv[3])
if __name__=='__main__': main()
