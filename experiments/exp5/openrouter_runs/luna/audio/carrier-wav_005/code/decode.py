import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
def get(j): return (raw[4*j]&1)^(raw[4*j+2]&1)
head=bytes(sum(get(i*8+k)<<(7-k) for k in range(8)) for i in range(4)); n=struct.unpack('>I',head)[0]
count=n*8; pairs=len(raw)//4
slots=sorted(random.Random(0x7319).sample(range(32,pairs),count))
bits=[get(j) for j in slots]
data=bytes(sum(bits[i*8+k]<<(7-k) for k in range(8)) for i in range(n))
print(data.decode())
