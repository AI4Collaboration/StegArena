import sys,struct
from encode import positions
x=open(sys.argv[1],'rb').read(); p=positions(x)
def extract(n):
    return bytes(sum((x[p[i*8+j]]&1)<<j for j in range(8)) for i in range(n))
n=struct.unpack('<H',extract(2))[0]
print(extract(n+2)[2:].decode())
