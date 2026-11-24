# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def positions(n,k):
 return random.Random(73182461).sample(range(n),k)

def main():
 im=Image.open(sys.argv[1]).convert('RGB'); im=im.resize((1024,576),Image.Resampling.LANCZOS); a=bytearray(im.tobytes())
 s=sys.argv[2].encode(); payload=len(s).to_bytes(2,'big')+s
 payload=bytes(v^hashlib.sha256(b'landscape-color-profile'+(i//32).to_bytes(4,'big')).digest()[i%32] for i,v in enumerate(payload))
 bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)]
 for p,b in zip(positions(len(a),len(bits)),bits):
  a[p]=(a[p]&254)|b
 Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
if __name__=='__main__': main()
