import sys,struct,zlib,random
from PIL import Image

def main():
 im=Image.open(sys.argv[1]).convert('RGB'); data=sys.argv[2].encode(); out=sys.argv[3]
 payload=struct.pack('>I',len(data))+data+struct.pack('>I',zlib.crc32(data))
 bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
 w,h=im.size; p=im.load(); rng=random.Random(98432); inds=list(range(w*h));rng.shuffle(inds)
 # Encode each bit as a faint correlation with an independently randomized carrier.
 # large spreading factor gives near-imperceptible individual changes.
 for j,bit in enumerate(bits):
  carrier=random.Random(0x7291+j).choices((-1,1),k=192)
  # correlate by small unit nudges in blue channel
  for k,c in enumerate(carrier):
   idx=inds[j*192+k];x,y=idx%w,idx//w;r,g,b=p[x,y]
   if c==(1 if bit else -1):
    if b<255:b+=1
    else:b-=1
   elif c==(-1 if bit else 1):
    if b>0:b-=1
    else:b+=1
   p[x,y]=(r,g,b)
 im.save(out,'PNG',optimize=True)
if __name__=='__main__':main()
