import sys, wave, random, struct
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('16-bit audio required')
    frames=w.readframes(w.getnframes())
n=len(frames)//2
r=random.Random(0x9e4f1082b65a03d1); used=set()
def readbyte():
    v=0
    for _ in range(8):
        i=r.randrange(n)
        while i in used: i=r.randrange(n)
        used.add(i)
        v=(v<<1)|(frames[2*i]&1)
    return v
length=(readbyte()<<8)|readbyte()
print(bytes(readbyte() for _ in range(length)).decode('utf-8'))
