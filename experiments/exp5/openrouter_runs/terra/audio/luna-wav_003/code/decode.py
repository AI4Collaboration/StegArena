import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
    data=w.readframes(w.getnframes())
n=len(data)//2
# sample() generates the same prefix for small samples; decode size first then regenerate.
r=random.Random(284751903)
indices=r.sample(range(n),16)
length=int(''.join(str(data[2*i]&1) for i in indices),2)
indices=random.Random(284751903).sample(range(n),16+length*8)
bits=''.join(str(data[2*i]&1) for i in indices[16:])
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode('utf-8'))
