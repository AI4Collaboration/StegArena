import sys
from encode import read,locations,mask

def extract(pix,n):
    indices=locations(len(pix),n*8); out=bytearray(n)
    for j,i in enumerate(indices): out[j//8]|=(pix[i]&1)<<(7-j%8)
    return bytes(a^b for a,b in zip(out,mask(n)))
# sample() prefixes remain consistent for the short payload used here.
pix=read(sys.argv[1])[3]
n=int.from_bytes(extract(pix,2),'big')
print(extract(pix,n+2)[2:].decode())
