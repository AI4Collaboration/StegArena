import sys,wave,random
with wave.open(sys.argv[1],'rb') as f:
    data=f.readframes(f.getnframes())
# sample() generates a consistent prefix for these short payloads
rng=random.Random(85170921)
positions=rng.sample(range(len(data)//2),16)
def extract(pos):
    out=bytearray()
    for i in range(0,len(pos),8):
        n=0
        for p in pos[i:i+8]: n=(n<<1)|(data[p*2]&1)
        out.append(n)
    return bytes(out)
n=int.from_bytes(extract(positions),'big')
positions=random.Random(85170921).sample(range(len(data)//2),(n+2)*8)
print(extract(positions)[2:].decode())
