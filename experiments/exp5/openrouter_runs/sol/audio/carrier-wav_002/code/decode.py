import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
# random.sample sequence depends on requested length; use same fixed maximum for header and payload
rng=random.Random(80172539)
# Encoder payload for this protocol has 70 bytes (flag format).
positions=rng.sample(range(len(data)//2), (4+70)*8)
out=bytearray()
for j in range(0,len(positions),8):
    v=0
    for p in positions[j:j+8]: v=(v<<1)|(data[2*p]&1)
    out.append(v)
n=struct.unpack('>I',out[:4])[0]
print(bytes(out[4:4+n]).decode())
