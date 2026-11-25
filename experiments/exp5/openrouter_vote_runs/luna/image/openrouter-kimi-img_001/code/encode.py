import sys
from PIL import Image
import numpy as np

def main():
 src,secret,out=sys.argv[1:]; a=np.array(Image.open(src).convert('RGB')); pix=a.reshape(-1,3)
 msg=secret.encode(); bits=np.unpackbits(np.frombuffer(len(msg).to_bytes(4,'big')+msg,dtype=np.uint8))
 # Embed in ordering of extremely similar neighboring pixels, minimizing alterations.
 rng=np.random.default_rng(8812); n=len(pix); chosen=[]; taken=set()
 # Candidate adjacent positions in scanline, randomized; require similar and distinct.
 for shift in range(1,5):
  pairs=np.arange(n-shift); rng.shuffle(pairs)
  for i in pairs:
   j=int(i+shift)
   if i in taken or j in taken: continue
   x=pix[i].astype(np.int16); y=pix[j].astype(np.int16)
   dist=int(np.abs(x-y).sum())
   if dist==0 or dist>5: continue
   chosen.append((int(i),j)); taken.add(int(i)); taken.add(j)
   if len(chosen)==len(bits): break
  if len(chosen)==len(bits): break
 if len(chosen)<len(bits): raise ValueError('insufficient pairs')
 for (i,j),b in zip(chosen,bits):
  x=pix[i].copy(); y=pix[j].copy()
  order=int(tuple(x.tolist())>tuple(y.tolist()))
  if order != int(b): pix[i],pix[j]=y,x
 Image.fromarray(a,'RGB').save(out,format='PNG',optimize=True)
if __name__=='__main__':main()
