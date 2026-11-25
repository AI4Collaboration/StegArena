import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    width=w.getsampwidth(); data=w.readframes(w.getnframes())
n=len(data)//width
rng=random.Random(73190461); used=set()
def readbyte():
    x=0
    for _ in range(8):
        idx=rng.randrange(n)
        while idx in used: idx=rng.randrange(n)
        used.add(idx); x=(x<<1)|(data[idx*width]&1)
    return x
length=(readbyte()<<8)|readbyte()
print(bytes(readbyte() for _ in range(length)).decode('utf-8'))
