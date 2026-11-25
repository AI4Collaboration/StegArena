import sys,hashlib,random
from PIL import Image,ImageFilter

def crypt(b,key):
 out=b'';i=0
 while len(out)<len(b):out+=hashlib.sha256(key+i.to_bytes(4,'big')).digest();i+=1
 return bytes(x^y for x,y in zip(b,out))
def main():
 im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;key=b'natural-texture-v2'
 px=list(im.getdata()); ep=list(im.convert('L').filter(ImageFilter.Kernel((3,3),(-1,-1,-1,-1,8,-1,-1,-1,-1),scale=1,offset=128)).getdata()); candidates=[i for i,v in enumerate(ep) if v>=152 and v<=231 and min(px[i])>14 and max(px[i])<241 and i//w>0 and i//w<h-1 and i%w>0 and i%w<w-1 and 2<i<w*h-3]
 rng=random.Random(int.from_bytes(hashlib.sha256(key+b'p').digest(),'big'));rng.shuffle(candidates)
 def get(n):return bytes(sum((px[p][2]&1)<<(7-j) for j,p in enumerate(candidates[i:i+8])) for i in range(0,n*8,8))
 n=int.from_bytes(crypt(get(2),key),'big');raw=crypt(get(n+2),key);sys.stdout.write(raw[2:].decode())
if __name__=='__main__':main()
