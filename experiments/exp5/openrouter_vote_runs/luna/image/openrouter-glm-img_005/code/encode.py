import sys,random,struct
from PIL import Image

def main():
 src,secret,dst=sys.argv[1:]; im=Image.open(src).convert('RGB'); raw=secret.encode(); payload=b'SG1'+struct.pack('>H',len(raw))+raw
 bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
 w,h=im.size; p=im.load(); rng=random.Random(0x51a7)
 ids=list(range(w*h));rng.shuffle(ids)
 pairs=[]
 for i in range(0,len(ids)-1,2): pairs.append((ids[i],ids[i+1]))
 for bit,(a,b) in zip(bits,pairs):
  ax,ay=a%w,a//w; bx,by=b%w,b//w
  ca=p[ax,ay]; cb=list(p[bx,by]); parity=(ca[2]+cb[2])&1
  if parity!=bit:
   cb[2]=cb[2]+1 if cb[2]<255 else cb[2]-1
   p[bx,by]=tuple(cb)
 im.save(dst,format='PNG',optimize=True)
if __name__=='__main__':main()
