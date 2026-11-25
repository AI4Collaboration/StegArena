import sys,wave,random
with wave.open(sys.argv[1],'rb') as w: b=w.readframes(w.getnframes())
r=random.Random(476283); idx=r.sample(range(len(b)//2),560*9)
out=[]
for i in range(0,len(idx),9):out.append(int(sum(b[2*j]&1 for j in idx[i:i+9])>=5))
print(bytes(sum(out[i+k]<<k for k in range(8)) for i in range(0,len(out),8)).decode())
