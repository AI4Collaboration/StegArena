import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams();data=w.readframes(p.nframes)
r=random.Random(92740183);positions=r.sample(range(len(data)//p.sampwidth),8192)
def read(n):
 b=bytearray(n)
 for i in range(n*8):b[i//8]|=(data[positions[i]*p.sampwidth]&1)<<(7-i%8)
 mask=hashlib.shake_256(b'audio-dither-v1').digest(n)
 return bytes(x^y for x,y in zip(b,mask))
n=int.from_bytes(read(2),'big');print(read(n+2)[2:].decode())
