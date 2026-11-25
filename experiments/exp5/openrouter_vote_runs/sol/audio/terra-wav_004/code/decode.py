import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w:
    width=w.getsampwidth(); data=w.readframes(w.getnframes())
# Sampling draws depend on total count; use a fixed capacity shared with encoder.
def read(n):
    positions=random.Random(7319237).sample(range(len(data)//width),n*8)
    raw=bytearray(n)
    for i,pos in enumerate(positions): raw[i//8]|=(data[pos*width]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'audio-payload-v1').digest(n)
    return bytes(a^b for a,b in zip(raw,mask))
length=int.from_bytes(read(4),'big')
if length>4096: raise ValueError('Invalid payload')
print(read(length+4)[4:].decode())
