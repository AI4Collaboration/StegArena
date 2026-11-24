import sys, wave, random
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
    data=w.readframes(w.getnframes())
r=random.Random(0x7f6c218ea56d04b3); used=set(); n=len(data)//2
def getbyte():
    value=0
    for _ in range(8):
        p=r.randrange(n)
        while p in used: p=r.randrange(n)
        used.add(p); value=(value<<1)|(data[2*p]&1)
    return value
size=(getbyte()<<8)|getbyte()
print(bytes(getbyte() for _ in range(size)).decode('utf-8'))
