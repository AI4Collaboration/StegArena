import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams();raw=w.readframes(p.nframes)
n=len(raw)//2
rng=random.Random(0x51a7)
pos=rng.sample(range(n),len('flag{35909f4097765eb88046a8535ec79a5b00b0dc242199d6d9398128fcbfaf5373}'.encode())*8)
bits=[]
for i in pos:
 j=i*2; bits.append(str((raw[j]|raw[j+1]<<8)&1))
b=bytes(int(''.join(bits[i:i+8]),2) for i in range(0,len(bits),8))
print(b.decode())
