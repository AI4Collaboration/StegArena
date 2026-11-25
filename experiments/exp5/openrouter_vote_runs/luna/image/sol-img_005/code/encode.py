import sys, random
from PIL import Image

def main():
 src,secret,dst=sys.argv[1:4]; im=Image.open(src).convert('RGBA'); w,h=im.size
 raw=secret.encode(); payload=len(raw).to_bytes(2,'big')+raw
 # Alpha channel is visually irrelevant over the source; sparse opaque/near-opaque values.
 rng=random.Random(0x51A7E); pos=list(range(w*h)); rng.shuffle(pos)
 px=im.load()
 for i,b in enumerate(bit for v in payload for bit in ((v>>k)&1 for k in range(7,-1,-1))):
  x,y=pos[i]%w,pos[i]//w; r,g,bl,a=px[x,y]; px[x,y]=(r,g,bl,254|b)
 im.save(dst,'PNG',optimize=True)
if __name__=='__main__':main()
