import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
    p=w.getparams(); raw=w.readframes(w.getnframes())
ns=len(raw)//2
rng=random.Random(918273645)
count=2+len('flag{ad1f65b1441cce33751dca85d07c6814119d236b82d0dd44b852dafac31ddb69}')
bits=count*8
pos=rng.sample(range(ns),bits*3)
out=bytearray()
for i in range(bits):
    bit=round(sum(struct.unpack_from('<h',raw,pos[i*3+j]*2)[0]&1 for j in range(3))/3)
    if i%8==0: out.append(0)
    out[-1]=(out[-1]<<1)|bit
n=int.from_bytes(out[:2],'big')
print(out[2:2+n].decode())
