import sys,wave,struct
from encode import positions,mask
with wave.open(sys.argv[1],'rb') as w:
    width=w.getsampwidth(); data=w.readframes(w.getnframes())
p=positions(len(data)//width,8192)
def extract(count):
    out=bytearray(count)
    for i,j in enumerate(p[:count*8]):out[i//8]|=(data[j*width]&1)<<(7-i%8)
    return bytes(a^b for a,b in zip(out,mask(count)))
n=struct.unpack('>I',extract(4))[0]
if n>1020:raise ValueError('Invalid payload')
print(extract(n+4)[4:].decode())
