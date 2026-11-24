import sys,wave,struct,hashlib,random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
assert p.sampwidth==2
msg=secret.encode(); bits=[]
for b in msg:
 bits.extend((b>>(7-i))&1 for i in range(8))
# randomized, sparse, deterministic carriers, repeated per bit
seed=hashlib.sha256(b'wave-carrier-v2').digest(); rng=random.Random(int.from_bytes(seed,'big'))
# use all interleaved samples; each bit 127 distinct spread positions
N=len(raw)//2; total=len(bits)*127
positions=rng.sample(range(N),total)
for j,bit in enumerate(bits):
 for k in range(127):
  idx=positions[j*127+k]; off=idx*2; x=struct.unpack_from('<h',raw,off)[0]
  if (x&1)!=bit:
   if x==32767: x-=1
   elif x==-32768: x+=1
   else: x += 1 if rng.getrandbits(1) else -1
   struct.pack_into('<h',raw,off,x)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(raw)
