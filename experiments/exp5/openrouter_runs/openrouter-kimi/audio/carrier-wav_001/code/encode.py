import sys,wave,array,random
src,secret,dst=sys.argv[1:]
data=secret.encode()+b'\0'
bits=[(b>>i)&1 for b in data for i in range(8)]
N=32
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw)
r=random.Random(0x51A7)
for j,bit in enumerate(bits):
 mask=r.getrandbits(1)
 start=j*N
 flip=r.randrange(N)
 parity=0
 for k in range(start,start+N): parity^=a[k]&1
 want=bit^mask
 if parity!=want:
  k=start+flip
  if a[k]==32767:a[k]-=1
  else:a[k]+=1
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(a.tobytes())
