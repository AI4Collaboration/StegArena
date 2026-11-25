import sys,wave,hashlib,math
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); raw=w.readframes(w.getnframes())
n=len(raw)//2
seed=hashlib.sha256(b'wave-carrier-position-v1').digest(); start=int.from_bytes(seed[:8],'big')%n; step=int.from_bytes(seed[8:16],'big')%n or 1
while math.gcd(step,n)!=1: step=(step+1)%n or 1
pos=start
def byte():
 global pos
 v=0
 for k in range(8):
  v|=(raw[pos*2]&1)<<k; pos=(pos+step)%n
 return v
length=byte()*256+byte()
print(bytes(byte() for _ in range(length)).decode())
