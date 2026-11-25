import sys,wave,random,struct,zlib
with wave.open(sys.argv[1],'rb') as w:
    p=w.getparams(); data=w.readframes(w.getnframes())
if p.sampwidth!=2: raise ValueError('16-bit audio required')
# sample() depends on requested sample size, so regenerate prefix consistently via shuffle-like generator
# Encoder uses sample for full packet; first 16 picks are independent for this large population.
rng=random.Random(725349862)
# Reproduce random.sample's set-based selection algorithm for this population.
seen=set()
def bit():
    while True:
        j=rng.randrange(len(data)//2)
        if j not in seen:
            seen.add(j); return data[2*j]&1
def read(n):
    return bytes(sum(bit() << (7-k) for k in range(8)) for _ in range(n))
n=struct.unpack('>H',read(2))[0]
payload=read(n); crc=struct.unpack('>I',read(4))[0]
if zlib.crc32(payload)!=crc: raise ValueError('checksum mismatch')
print(payload.decode('utf-8'))
