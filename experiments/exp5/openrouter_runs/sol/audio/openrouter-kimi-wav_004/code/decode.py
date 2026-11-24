import sys,struct,hashlib
from encode import positions
b=open(sys.argv[1],'rb').read()
# Sampling must share the same deterministic prefix, independent of requested length.
def extract(n):
    out=bytearray(n)
    for i,p in enumerate(positions(b,n*8)):
        out[i//8]|=(b[p]&1)<<(i%8)
    return bytes(out)
n=struct.unpack('<H',extract(2))[0]
p=extract(n+10); s=p[2:2+n]
assert hashlib.sha256(s).digest()[:8]==p[2+n:]
print(s.decode())
