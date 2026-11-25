import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
# sample() prefixes are stable for these small payload sizes; use matching size after reading length.
def read(k):
    locations=random.Random(754130826).sample(range(len(data)//2),k*8)
    result=bytearray(k)
    for j,p in enumerate(locations):
        result[j//8]|=(data[2*p]&1)<<(7-j%8)
    return bytes(result)
n=int.from_bytes(read(2),'big')
print(read(n+2)[2:].decode())
