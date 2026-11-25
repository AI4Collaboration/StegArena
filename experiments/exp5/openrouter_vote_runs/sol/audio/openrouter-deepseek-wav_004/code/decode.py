import sys,wave
from encode import positions,mask
with wave.open(sys.argv[1],'rb') as w:
    sw=w.getsampwidth(); data=w.readframes(w.getnframes())
p=positions(len(data)//sw,8192)
def extract(n):
    b=bytearray(n)
    for k in range(n*8): b[k//8]|=(data[p[k]*sw]&1)<<(7-k%8)
    return bytes(a^c for a,c in zip(b,mask(n)))
n=int.from_bytes(extract(2),'big')
print(extract(n+2)[2:].decode())
