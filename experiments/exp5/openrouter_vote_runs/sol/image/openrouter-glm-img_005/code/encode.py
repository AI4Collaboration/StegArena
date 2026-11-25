# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def positions(n,k):
 return random.Random(48319027).sample(range(n), k)

def main():
 im=Image.open(sys.argv[1]).convert('RGB').resize((1024,576)); a=bytearray(im.tobytes())
 s=sys.argv[2].encode(); data=len(s).to_bytes(2,'big')+s
 mask=hashlib.shake_256(b'palette-dither-v1').digest(len(data)); data=bytes(x^y for x,y in zip(data,mask))
 for j,p in enumerate(positions(len(a),len(data)*8)):
  a[p]=(a[p]&254)|((data[j//8]>>(7-j%8))&1)
 Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
if __name__=='__main__':main()
