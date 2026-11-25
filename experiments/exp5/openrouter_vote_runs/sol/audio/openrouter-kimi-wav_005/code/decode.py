import sys,wave,hashlib
from encode import positions
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
def read(count):
    pos=positions(len(data)//2,count*8); payload=bytearray()
    for i in range(0,len(pos),8):
        v=0
        for p in pos[i:i+8]: v=(v<<1)|(data[2*p]&1)
        payload.append(v)
    return payload
n=int.from_bytes(read(2),'big')
payload=read(n+10); raw=bytes(payload[2:2+n])
assert hashlib.sha256(raw).digest()[:8]==payload[2+n:2+n+8]
print(raw.decode())
