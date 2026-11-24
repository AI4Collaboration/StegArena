import sys, wave, math, struct
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
n=len(raw)//2
a=104729
while math.gcd(a,n)!=1: a+=1
def getbits(k):
    for i in range(k):
        pos=(a*i+271828)%n
        yield int.from_bytes(raw[pos*2:pos*2+2],'little',signed=True)&1
it=getbits(100000)
length=0
for _ in range(32): length=(length<<1)|next(it)
if length>100000: raise ValueError('invalid embedded payload')
bits=it
out=bytearray()
for _ in range(length):
    v=0
    for b in [next(bits) for _ in range(8)]: v=(v<<1)|b
    out.append(v)
print(out.decode('utf-8'),end='')
