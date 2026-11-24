import sys
from PIL import Image

def main():
 src, secret, out=sys.argv[1:4]
 im=Image.open(src).convert('RGB')
 data=secret.encode()
 payload=len(data).to_bytes(2,'big')+data
 bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
 pix=im.load(); w,h=im.size
 if len(bits)>w*h: raise ValueError('image too small')
 # Embed in blue-channel LSBs in a deterministic permutation, reducing detectable sequential structure.
 import random
 indices=list(range(w*h)); random.Random(0x51a7).shuffle(indices)
 for n,bit in enumerate(bits):
  x,y=indices[n]%w,indices[n]//w
  r,g,b=pix[x,y]; pix[x,y]=(r,(g&254)|bit,b)
 im.save(out,format='PNG',optimize=True)
if __name__=='__main__': main()
