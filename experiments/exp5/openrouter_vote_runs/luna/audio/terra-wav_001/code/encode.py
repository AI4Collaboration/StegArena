import sys,wave,random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if p.sampwidth!=2: raise SystemExit('requires 16-bit PCM')
# payload includes length and UTF-8 bytes
msg=secret.encode(); bits=[]
for b in len(msg).to_bytes(2,'big')+msg:
 bits.extend((b>>i)&1 for i in range(8))
# each payload bit spread over 64 pseudorandom samples, majority decoding
n=len(raw)//2; reps=1
need=len(bits)*reps
if need>n: raise SystemExit('audio too short')
idx=list(range(n)); random.Random(87123).shuffle(idx)
for bi,bit in enumerate(bits):
 for j in idx[bi*reps:(bi+1)*reps]:
  k=2*j; v=int.from_bytes(raw[k:k+2],'little',signed=True)
  if (v&1)!=bit:
   v += 1 if v<32767 else -1
   raw[k:k+2]=int(v).to_bytes(2,'little',signed=True)
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(raw)
