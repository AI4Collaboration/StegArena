import sys,hashlib
from PIL import Image
K=b'dune-palette-2025'
def stream(s,n):return hashlib.shake_256(s).digest(n)
def main():
 src,secret,dst=sys.argv[1:4];d=secret.encode();p=len(d).to_bytes(2,'big')+d
 im=Image.open(src).convert('RGB');a=bytearray(im.tobytes());bits=[(b>>i)&1 for b in p for i in range(7,-1,-1)]
 m=stream(K,(len(bits)+7)//8);bits=[b^((m[i//8]>>(7-i%8))&1) for i,b in enumerate(bits)]
 used=set();state=0
 for i in range(len(bits)*11):
  while 1:
   c=stream(K+b'p'+state.to_bytes(4,'big'),65536);state+=1
   for j in range(0,len(c)-3,4):
    x=int.from_bytes(c[j:j+4],'big')%len(a)
    if x not in used:used.add(x);a[x]=(a[x]&254)|bits[i//11];break
   else:continue
   break
 Image.frombytes('RGB',im.size,bytes(a)).save(dst,optimize=True)
if __name__=='__main__':main()
