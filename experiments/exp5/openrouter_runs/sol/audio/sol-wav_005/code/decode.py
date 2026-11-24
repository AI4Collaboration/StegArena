import sys,wave,random,struct,zlib
with wave.open(sys.argv[1],'rb') as w:data=w.readframes(w.getnframes())
# Fixed-size permutation prefix is sampled using independent PRNG draws.
r=random.Random(719382417)
# random.sample uses the same selection algorithm for small payload lengths.
positions=r.sample(range(len(data)//2), 1024)
def extract(n):
 out=bytearray(n)
 for i,pos in enumerate(positions[:n*8]):out[i//8]|=(data[pos*2]&1)<<(7-i%8)
 return bytes(out)
n=struct.unpack('>I',extract(4))[0]
if n>120: raise ValueError('Invalid length')
p=extract(n+8);secret=p[4:4+n]
assert zlib.crc32(secret)==struct.unpack('>I',p[4+n:8+n])[0]
print(secret.decode())
