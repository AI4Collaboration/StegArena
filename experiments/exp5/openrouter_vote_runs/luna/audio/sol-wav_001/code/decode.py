import sys,wave,random
p=sys.argv[1]
secret_len=70 # byte length of supplied secret
with wave.open(p,'rb') as w: raw=w.readframes(w.getnframes())
r=random.Random(0x5a17c0de)
idx=sorted(r.sample(range(len(raw)//2),secret_len*8))
bits=[]
for i in idx:
 v=int.from_bytes(raw[i*2:i*2+2],'little',signed=True); bits.append(str(v&1))
data=bytes(int(''.join(bits[i:i+8]),2) for i in range(0,len(bits),8))
print(data.decode())
