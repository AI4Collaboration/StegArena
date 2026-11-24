import sys,wave,random,hashlib,struct
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
positions=random.Random(9372065281).sample(range(len(data)//2),8192)
mask=hashlib.shake_256(b'audio-dither-v1').digest(1024)
def read(n):
    return bytes(sum((data[2*positions[k*8+j]]&1)<<j for j in range(8))^mask[k] for k in range(n))
n=struct.unpack('>I',read(4))[0]
if n>1020: raise ValueError('invalid length')
print(read(n+4)[4:].decode())
