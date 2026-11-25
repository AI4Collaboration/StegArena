import sys,wave,hashlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if p.sampwidth != 2: raise SystemExit('expected 16-bit PCM')
data=secret.encode(); msg=len(data).to_bytes(2,'big')+data
bits=[(b >> k)&1 for b in msg for k in range(8)]
n=len(raw)//2
seed=hashlib.sha256(b'wave-carrier-position-v1').digest()
start=int.from_bytes(seed[:8],'big')%n
step=int.from_bytes(seed[8:16],'big')%n or 1
while __import__('math').gcd(step,n)!=1: step=(step+1)%n or 1
pos=start
for bit in bits:
 i=pos*2
 raw[i]=(raw[i]&0xfe)|bit
 pos=(pos+step)%n
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(raw)
