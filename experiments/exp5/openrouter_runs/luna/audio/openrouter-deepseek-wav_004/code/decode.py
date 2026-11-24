import sys,wave,random
p=sys.argv[1]
with wave.open(p,'rb') as w:
 n=w.getnframes(); raw=w.readframes(n)
N=len(raw)//2; reps=101
r=random.Random(271828); inds=r.sample(range(N),200000) # recover first 2-byte length + up to 255 bytes
bits=[]
for k in range(200000//reps):
 vals=[raw[inds[k*reps+j]*2]&1 for j in range(reps)]
 bits.append(int(sum(vals)>reps//2))
by=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits)-7,8))
size=int.from_bytes(by[:2],'big')
print(by[2:2+size].decode(),end='')
