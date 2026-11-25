import sys,wave,random,hashlib,struct
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
positions=random.Random(917240581).sample(range(len(data)//2),8192)
mask=hashlib.shake_256(b'audio-dither-v1').digest(1024)
def read(n):
    return bytes(sum((data[2*positions[j*8+k]]&1)<<k for k in range(8))^mask[j] for j in range(n))
n=struct.unpack('>I',read(4))[0]
print(read(4+n)[4:].decode())
