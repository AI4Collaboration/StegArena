import sys,hashlib,random
from PIL import Image,ImageFilter

def crypt(b,key):
 out=b'';i=0
 while len(out)<len(b):out+=hashlib.sha256(key+i.to_bytes(4,'big')).digest();i+=1
 return bytes(x^y for x,y in zip(b,out))
def main():
 src,secret,dst=sys.argv[1:4]; key=b'natural-texture-v2'; data=secret.encode(); raw=crypt(len(data).to_bytes(2,'big')+data,key)
 bits=[b>>(7-j)&1 for b in raw for j in range(8)]
 im=Image.open(src).convert('RGB'); w,h=im.size
 # Deterministic texture map; only busy pixels are eligible.
 gray=im.convert('L'); edges=gray.filter(ImageFilter.Kernel((3,3),(-1,-1,-1,-1,8,-1,-1,-1,-1),scale=1,offset=128)); ep=list(edges.getdata())
 px=list(im.getdata()); candidates=[i for i,v in enumerate(ep) if v>=152 and v<=231 and min(px[i])>14 and max(px[i])<241 and i//w>0 and i//w<h-1 and i%w>0 and i%w<w-1 and 2<i<w*h-3]
 rng=random.Random(int.from_bytes(hashlib.sha256(key+b'p').digest(),'big')); rng.shuffle(candidates)
 if len(bits)>len(candidates):raise ValueError('capacity')
 for i,bit in zip(candidates,bits):
  p=list(px[i]); v=p[2]
  if (v&1)!=bit:p[2]=v+(1 if v<255 and (v==0 or rng.randrange(2)) else -1)
  px[i]=tuple(p)
 im.putdata(px);im.save(dst,'PNG',optimize=True)
if __name__=='__main__':main()
