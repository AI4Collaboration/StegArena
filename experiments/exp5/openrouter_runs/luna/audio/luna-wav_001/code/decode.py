import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 raw=w.readframes(w.getnframes()); ns=len(raw)//2
 r=random.Random(0x51a7c0de); pos=r.sample(range(ns),ns)
 def read(n):
  return ''.join(str(int.from_bytes(raw[i*2:i*2+2],'little',signed=True)&1) for i in pos[:n])
 n=int(read(16),2); bits=read(16+n*8)
 data=bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8)); print(data.decode(),end='')
