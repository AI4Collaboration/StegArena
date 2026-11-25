import sys, hashlib, random
from PIL import Image
src, secret, dst=sys.argv[1:4]
im=Image.open(src).convert('RGB')
w,h=im.size
raw=secret.encode()
# Length-prefixed payload, bit stream
payload=len(raw).to_bytes(2,'big')+raw
bits=[(b >> shift)&1 for b in payload for shift in range(7,-1,-1)]
pix=im.load(); n=w*h
seed=hashlib.sha256(b'picture-carrier-v1').digest()
# Deterministic permutation through an affine sequence; avoid sequential artifacts.
a=int.from_bytes(seed[:8],'big')%n
while a==0 or __import__('math').gcd(a,n)!=1: a=(a+1)%n
b=int.from_bytes(seed[8:16],'big')%n
order=list(range(n)); random.Random(0x71823).shuffle(order)
for i,bit in enumerate(bits):
 p=order[i]; x=p%w;y=p//w
 r,g,bl=pix[x,y]
 if bl&1 != bit:
  if bl<255: bl+=1
  else: bl-=1
  pix[x,y]=(r,g,bl)
im.save(dst,format='PNG',optimize=True)
