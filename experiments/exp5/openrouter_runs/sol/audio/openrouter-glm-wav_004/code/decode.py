import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 data=w.readframes(w.getnframes())
# sample uses a stable algorithm for these small sample sizes
rng=random.Random(97352741)
positions=rng.sample(range(len(data)//2),32)
def unpack(positions):
 out=bytearray(len(positions)//8)
 for i,p in enumerate(positions):out[i//8]|=(data[2*p]&1)<<(7-i%8)
 return bytes(out)
n=int.from_bytes(unpack(positions),'big')
rng=random.Random(97352741)
positions=rng.sample(range(len(data)//2),(n+4)*8)
sys.stdout.write(unpack(positions)[4:].decode())
