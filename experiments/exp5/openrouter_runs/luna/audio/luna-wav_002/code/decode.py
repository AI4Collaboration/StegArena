import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
    p=w.getparams(); raw=w.readframes(p.nframes)
ns=len(raw)//2
r=random.Random(0x5147)
# read header first
positions=sorted(r.sample(range(ns), ns))[:16]
def read(pos): return struct.unpack_from('<h',raw,pos*2)[0]&1
header=bytearray(2)
for i,pos in enumerate(positions): header[i//8]|=read(pos)<<(i%8)
n=struct.unpack('>H',header)[0]
r=random.Random(0x5147); positions=sorted(r.sample(range(ns), ns))[:16+8*n]
out=bytearray(n)
for i,pos in enumerate(positions[16:]): out[i//8]|=read(pos)<<(i%8)
print(out.decode(),end='')
