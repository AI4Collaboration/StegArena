import sys,wave,random,hashlib
src,key,dst=sys.argv[1:]
with wave.open(src,'rb') as w:p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
bits=[(x>>i)&1 for x in key.encode() for i in range(8)]
# Encode bits as parity of many dispersed low-bit samples; decoder extracts majority.
rng=random.Random(476283)
n=len(raw)//2; groups=[]
# 9 replicas per bit in random sample locations, set sample lsb to desired bit
idx=rng.sample(range(n),len(bits)*9)
for z,(j) in enumerate(idx): raw[j*2]=(raw[j*2]&254)|bits[z//9]
with wave.open(dst,'wb') as w:w.setparams(p);w.writeframes(raw)
