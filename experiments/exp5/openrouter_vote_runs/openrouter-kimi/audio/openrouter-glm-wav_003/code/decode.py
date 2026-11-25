import sys,wave,array,hashlib,random
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw)
rep=512
# Length is two bytes, followed by message and SHA-256. Generate positions once.
rng=random.Random(0x51A7C0DE)
def positions(n):
    s=set()
    while len(s)<n: s.add(rng.randrange(len(a)))
    return iter(s)
def getbits(it,n):
    out=[]
    for _ in range(n):
        votes=0
        for _ in range(rep): votes+=a[next(it)]&1
        out.append(int(votes*2>rep))
    return out
def pack(bits):
    return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
it=positions(16*rep)
n=int.from_bytes(pack(getbits(it,16)),'big')
if not 0<n<10000: raise ValueError('invalid length')
rng=random.Random(0x51A7C0DF)
it=positions((n+32)*8*rep)
p=pack(getbits(it,(n+32)*8)); msg,digest=p[:-32],p[-32:]
if hashlib.sha256(msg).digest()!=digest: raise ValueError('bad checksum')
print(msg.decode())
