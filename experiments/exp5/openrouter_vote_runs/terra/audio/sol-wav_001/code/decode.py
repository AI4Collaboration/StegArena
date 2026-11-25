import sys,wave,random,hashlib,struct
with wave.open(sys.argv[1],'rb') as w: width=w.getsampwidth(); audio=w.readframes(w.getnframes())
n=len(audio)//width; rng=random.Random(764121829); seen=set()
def readbyte():
    v=0
    for _ in range(8):
        p=rng.randrange(n)
        while p in seen: p=rng.randrange(n)
        seen.add(p); v=(v<<1)|(audio[width*p]&1)
    return v
head=bytes(readbyte() for _ in range(4)); mask=hashlib.shake_256(b'audio message masking v1').digest(4)
size=struct.unpack('>I',bytes(a^b for a,b in zip(head,mask)))[0]
if size>100000 or (size+4)*8>n: raise ValueError('invalid message length')
data=bytes(readbyte() for _ in range(size)); mask=hashlib.shake_256(b'audio message masking v1').digest(size+4)[4:]
print(bytes(a^b for a,b in zip(data,mask)).decode())
