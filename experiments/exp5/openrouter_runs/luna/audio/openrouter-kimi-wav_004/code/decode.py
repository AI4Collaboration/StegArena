import sys,wave,struct,hashlib,random
p=sys.argv[1]
with wave.open(p,'rb') as w: params=w.getparams(); raw=w.readframes(w.getnframes())
N=len(raw)//2; rng=random.Random(int.from_bytes(hashlib.sha256(b'wave-carrier-v2').digest(),'big'))
# secret has known flag format length 79 = 632 bits
positions=rng.sample(range(N),560*127)
out=bytearray()
for j in range(560):
 ones=sum(struct.unpack_from('<H',raw,positions[j*127+k]*2)[0]&1 for k in range(127))
 out.append(ones>63)
print(bytes(sum(out[i+k]<<(7-k) for k in range(8)) for i in range(0,len(out),8)).decode())
