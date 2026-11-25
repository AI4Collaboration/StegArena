import sys,wave,struct,math
src,secret,out=sys.argv[1:]
b=secret.encode(); packet=struct.pack('>H',len(b))+b
bits=[(x>>(7-i))&1 for x in packet for i in range(8)]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
assert p.sampwidth==2
n=len(raw)//2
step=7919
while math.gcd(step,n)!=1: step+=2
for j,bit in enumerate(bits):
 k=((j*step)%n)*2
 raw[k]=(raw[k]&0xfe)|bit
with wave.open(out,'wb') as w:
 w.setparams(p); w.writeframes(raw)
