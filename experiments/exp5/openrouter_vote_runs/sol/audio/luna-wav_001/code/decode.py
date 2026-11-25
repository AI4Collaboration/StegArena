import sys,wave,hashlib,random
with wave.open(sys.argv[1],'rb') as w:data=w.readframes(w.getnframes())
rng=random.Random(913572119);used=set()
def read(n):
    result=bytearray()
    for _ in range(n):
        b=0
        for _ in range(8):
            pos=rng.randrange(len(data)//2)
            while pos in used:pos=rng.randrange(len(data)//2)
            used.add(pos);b=(b<<1)|(data[2*pos]&1)
        result.append(b)
    return result
h=read(2);mask=hashlib.shake_256(b'audio-dither-v2').digest(2)
n=int.from_bytes(bytes(a^b for a,b in zip(h,mask)),'big')
if n>10000:raise ValueError('Invalid data')
p=read(n);mask=hashlib.shake_256(b'audio-dither-v2').digest(n+2)[2:]
print(bytes(a^b for a,b in zip(p,mask)).decode())
