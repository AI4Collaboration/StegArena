import sys,wave,random,struct,hashlib
with wave.open(sys.argv[1],'rb') as f:
    p=f.getparams(); frames=f.readframes(f.getnframes())
if p.sampwidth!=2: raise ValueError('expected 16-bit audio')
r=random.Random(1934582025); used=set(); n=len(frames)//2
def byte():
    b=0
    for _ in range(8):
        i=r.randrange(2048,n)
        while i in used: i=r.randrange(2048,n)
        used.add(i); b=(b<<1)|(frames[2*i]&1)
    return b
mask=hashlib.shake_256(b'audio sample whitening 1934582025').digest(65537)
size=((byte()^mask[0])<<8)|(byte()^mask[1])
print(bytes(byte()^mask[i+2] for i in range(size)).decode())
