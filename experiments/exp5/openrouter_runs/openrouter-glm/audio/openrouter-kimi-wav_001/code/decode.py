import sys, wave
f = sys.argv[1]
w = wave.open(f); frames = w.readframes(w.getnframes()); w.close()
n = len(frames)//2
STEP = 1000
def bits(k):
    return [ frames[2*((i*STEP)%n)]&1 for i in range(k) ]
def tobytes(bs):
    return bytes(sum(bs[8*j+i]<<i for i in range(8)) for j in range(len(bs)//8))
b = bits(32)
ln = int.from_bytes(tobytes(b),'big')
d = bits(32+ln*8)
print(tobytes(d[32:]).decode())
