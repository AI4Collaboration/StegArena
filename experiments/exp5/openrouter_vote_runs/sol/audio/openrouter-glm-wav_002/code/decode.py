import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
 width=w.getsampwidth();a=w.readframes(w.getnframes())
# sampling is prefix-stable for this population and message size
rng=random.Random(20250617);mask=random.Random(4410017)
# reconstruct random.sample's selection for small samples
used=set()
def byte():
 value=0
 for _ in range(8):
  p=rng._randbelow(len(a)//width)
  while p in used:p=rng._randbelow(len(a)//width)
  used.add(p)
  value=(value<<1)|((a[p*width]&1)^mask.getrandbits(1))
 return value
n=struct.unpack('>I',bytes(byte() for _ in range(4)))[0]
if n>100000:raise ValueError('Invalid length')
sys.stdout.write(bytes(byte() for _ in range(n)).decode())
