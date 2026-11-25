import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); data=w.readframes(w.getnframes())
if p.sampwidth!=2: raise ValueError('requires 16-bit WAV')
r=random.Random(9172144)
# sample must match encoder's total sample call: use length-independent permutation instead
# length comes from initial 16 selected indices, random.sample prefix is stable for small selections
positions=r.sample(range(len(data)//2),16)
length=int(''.join(str(data[2*i]&1) for i in positions),2)
r=random.Random(9172144)
positions=r.sample(range(len(data)//2),16+length*8)
bits=''.join(str(data[2*i]&1) for i in positions[16:])
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
