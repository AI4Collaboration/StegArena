import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
 data=w.readframes(w.getnframes())
indices=random.Random(734295189).sample(range(len(data)//2),4096)
out=bytearray()
for j in range(0,len(indices),8):
 v=0
 for i in indices[j:j+8]:v=(v<<1)|(data[2*i]&1)
 out.append(v)
n=struct.unpack('>I',out[:4])[0]
print(out[4:4+n].decode())
