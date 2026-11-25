import sys
from PIL import Image
import numpy as np

def main():
 pix=np.array(Image.open(sys.argv[1]).convert('RGB')).reshape(-1,3); rng=np.random.default_rng(8812); n=len(pix); chosen=[]; taken=set()
 for shift in range(1,5):
  pairs=np.arange(n-shift); rng.shuffle(pairs)
  for i in pairs:
   j=int(i+shift)
   if i in taken or j in taken: continue
   x=pix[i].astype(np.int16); y=pix[j].astype(np.int16); dist=int(np.abs(x-y).sum())
   if dist==0 or dist>5: continue
   chosen.append((int(i),j)); taken.update((int(i),j))
   if len(chosen)>=32: break
  if len(chosen)>=32: break
 bits=[int(tuple(pix[i].tolist())>tuple(pix[j].tolist())) for i,j in chosen]
 nbytes=int.from_bytes(np.packbits(bits).tobytes(),'big')
 # Need know payload length: recover four byte header via first 32 bits, then decode enough.
 hdr=int.from_bytes(np.packbits(bits[:32]).tobytes(),'big')
 # Rebuild candidate stream, continuing selection.
 chosen=[]; taken=set()
 for shift in range(1,5):
  pairs=np.arange(n-shift); rng=np.random.default_rng(8812+shift-1); pairs=np.arange(n-shift); np.random.default_rng(8812).shuffle(pairs) if False else None
 # Reproduce exact generator progression used above
 rng=np.random.default_rng(8812); chosen=[]; taken=set()
 for shift in range(1,5):
  pairs=np.arange(n-shift); rng.shuffle(pairs)
  for i in pairs:
   j=int(i+shift)
   if i in taken or j in taken: continue
   x=pix[i].astype(np.int16); y=pix[j].astype(np.int16); dist=int(np.abs(x-y).sum())
   if dist==0 or dist>5: continue
   chosen.append((int(i),j)); taken.update((int(i),j))
   if len(chosen)>=32+hdr*8: break
  if len(chosen)>=32+hdr*8: break
 b=[int(tuple(pix[i].tolist())>tuple(pix[j].tolist())) for i,j in chosen]
 print(np.packbits(b[32:32+hdr*8]).tobytes().decode(),end='')
if __name__=='__main__':main()
