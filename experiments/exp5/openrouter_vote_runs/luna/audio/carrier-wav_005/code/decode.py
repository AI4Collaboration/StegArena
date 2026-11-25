import sys,wave,random,struct,hashlib
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes()); ns=len(raw)//2
rng=random.Random(0x5a17c0de); idx=set()
while len(idx)<(2+1024+8)*8: idx.add(rng.randrange(ns))
vals=[]
for i in idx:
 v=raw[2*i]|raw[2*i+1]<<8; vals.append(v&1)
# Must preserve insertion order in deterministic iteration; set iteration stable within process but encoder zip set iteration too
# recreate ordered list by same RNG draw sequence
rng=random.Random(0x5a17c0de); order=[]; seen=set()
while len(order)<len(idx):
 x=rng.randrange(ns)
 if x not in seen: seen.add(x); order.append(x)
bits=[(raw[2*i]|raw[2*i+1]<<8)&1 for i in order]
out=bytes(sum(bits[j+k]<<(7-k) for k in range(8)) for j in range(0,len(bits),8))
n=struct.unpack('>H',out[:2])[0]; msg=out[2:2+n]
if hashlib.sha256(msg).digest()[:8]!=out[2+n:2+n+8]: raise SystemExit('decode error')
print(msg.decode())
