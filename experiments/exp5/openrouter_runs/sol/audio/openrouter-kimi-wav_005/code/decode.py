import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 sw=w.getsampwidth();data=w.readframes(w.getnframes())
rng=random.Random(624198231)
positions=rng.sample(range(len(data)//sw),8192)
out=bytearray(1024)
for i,pos in enumerate(positions):
 out[i//8]|=((data[pos*sw]&1)^rng.getrandbits(1))<<(i%8)
length=int.from_bytes(out[:2],'big')
print(out[2:2+length].decode())
