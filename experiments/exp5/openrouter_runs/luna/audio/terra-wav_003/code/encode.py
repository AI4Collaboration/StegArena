import sys,wave,array,math
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams();raw=w.readframes(p.nframes)
a=array.array('h');a.frombytes(raw)
if sys.byteorder!='little':a.byteswap()
n=len(a); stride=n-1
while math.gcd(stride,n)!=1: stride-=2
bits=[(v>>s)&1 for v in (len(secret.encode()).to_bytes(2,'big')+secret.encode()) for s in range(7,-1,-1)]
pos=1357919 % n
for bit in bits:
 for _ in range(5): a[pos]=(a[pos]&~1)|bit;pos=(pos+stride)%n
if sys.byteorder!='little':a.byteswap()
with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(a.tobytes())
