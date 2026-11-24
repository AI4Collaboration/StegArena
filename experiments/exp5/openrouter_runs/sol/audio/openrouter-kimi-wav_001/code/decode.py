import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 sw=w.getsampwidth();data=w.readframes(w.getnframes())
rng=random.Random(73041982)
positions=rng.sample(range(len(data)//sw),4096)
b=bytearray()
for j in range(0,len(positions),8):
 v=0
 for i in positions[j:j+8]:v=(v<<1)|(data[i*sw]&1)
 b.append(v)
n=int.from_bytes(b[:2],'big');print(bytes(b[2:2+n]).decode())
