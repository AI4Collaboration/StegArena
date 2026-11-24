import sys
from PIL import Image
src,secret,dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
data=secret.encode()+b'\0'
bits=[(b>>i)&1 for b in data for i in range(8)]
pix=im.load(); w,h=im.size
# deterministic spread locations over image using permutation-like stepping
n=w*h; step=104729
while __import__('math').gcd(step,n)!=1: step+=2
start=7919%n
for k,bit in enumerate(bits):
 p=(start+k*step)%n; x=p%w;y=p//w
 r,g,b=pix[x,y]; pix[x,y]=(r,g,(b&254)|bit)
im.save(dst,format='PNG',compress_level=9)
