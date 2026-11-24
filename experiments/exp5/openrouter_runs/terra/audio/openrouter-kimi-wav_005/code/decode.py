import sys,wave,random,hashlib

def mask(n):
    out=b''; i=0
    while len(out)<n:
        out+=hashlib.sha256(b'audio-message-v1'+i.to_bytes(4,'big')).digest(); i+=1
    return out[:n]
def data_offset(b):
    p=12
    while p+8<=len(b):
        name=b[p:p+4]; n=int.from_bytes(b[p+4:p+8],'little')
        if name==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('missing data chunk')
p=sys.argv[1]; b=open(p,'rb').read(); o,n=data_offset(b)
with wave.open(p,'rb') as w: width=w.getsampwidth()
r=random.Random(914062918473); used=set()
def getbyte():
    x=0
    for _ in range(8):
        while True:
            j=r.randrange(n//width)
            if j not in used: used.add(j); break
        x=(x<<1)|(b[o+j*width]&1)
    return x
head=bytes(getbyte() for _ in range(2)); m=mask(2); size=int.from_bytes(bytes(a^c for a,c in zip(head,m)),'big')
if size>4096: raise ValueError('invalid message')
payload=bytes(getbyte() for _ in range(size)); m=mask(size+2)[2:]
print(bytes(a^c for a,c in zip(payload,m)).decode())
