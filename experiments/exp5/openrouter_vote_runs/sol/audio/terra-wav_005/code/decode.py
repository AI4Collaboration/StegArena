import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w:a=w.readframes(w.getnframes())
positions=random.Random(982341).sample(range(len(a)//2),8192)
def extract(count):
 b=bytearray(count)
 for i,pos in enumerate(positions[:count*8]):b[i//8]|=(a[pos*2]&1)<<(7-i%8)
 return bytes(x^y for x,y in zip(b,hashlib.shake_256(b'audio-dither').digest(count)))
n=int.from_bytes(extract(4),'big')
print(extract(4+n)[4:].decode())
