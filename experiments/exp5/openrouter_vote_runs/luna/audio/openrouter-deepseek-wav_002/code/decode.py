import sys,wave,random
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
n=len(raw)//2; positions=list(range(n)); random.Random(0x51A7E).shuffle(positions)
def byte(i):
 v=0
 for j in positions[i:i+8]: v=(v<<1)|(int.from_bytes(raw[j*2:j*2+2],'little',signed=True)&1)
 return v
length=(byte(0)<<8)|byte(1)
print(bytes(byte(i) for i in range(16,16+length*8,8)).decode(),end='')
