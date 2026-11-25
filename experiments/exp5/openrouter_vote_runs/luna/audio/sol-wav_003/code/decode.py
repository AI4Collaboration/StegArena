import sys,wave,math
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
n=len(raw)//2; step=7919
while math.gcd(step,n)!=1: step+=2
def bit(i): return raw[((i*step)%n)*2]&1
length=0
for i in range(16): length=(length<<1)|bit(i)
b=bytearray(length)
for j in range(length*8): b[j//8]=(b[j//8]<<1)|bit(16+j)
print(b.decode())
