import sys
from PIL import Image

def main():
 src, secret, out=sys.argv[1:4]
 im=Image.open(src).convert('RGB')
 # encode bits in blue channel, pseudorandom distributed positions
 import hashlib, random
 data=secret.encode()
 payload=len(data).to_bytes(2,'big')+data
 bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
 pix=im.load(); w,h=im.size
 rng=random.Random(0x51a7)
 # random distinct positions
 positions=rng.sample(range(w*h*3),len(bits))
 for pos,bit in zip(positions,bits):
  p,c=divmod(pos,3); x=p%w;y=p//w
  rgb=list(pix[x,y]); rgb[c]=(rgb[c]&254)|bit; pix[x,y]=tuple(rgb)
 im.save(out,format='PNG',optimize=True)
if __name__=='__main__': main()
