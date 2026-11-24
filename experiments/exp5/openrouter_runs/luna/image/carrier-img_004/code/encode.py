import sys, random
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB'); w,h=im.size
payload=secret.encode(); data=len(payload).to_bytes(4,'big')+payload
bits=[(b>>i)&1 for b in data for i in range(7,-1,-1)]
# Disperse bits over randomly selected color samples to minimize local artifacts.
N=w*h*3; start=1234567%N; step=104729
while __import__('math').gcd(step,N)!=1: step+=2
positions=[(start+i*step)%N for i in range(len(bits))]
pix=im.load()
for pos,bit in zip(positions,bits):
 i,c=divmod(pos,3); x,y=i%w,i//w; q=list(pix[x,y]); q[c]=(q[c]&254)|bit; pix[x,y]=tuple(q)
im.save(dst,format='PNG',optimize=False)
