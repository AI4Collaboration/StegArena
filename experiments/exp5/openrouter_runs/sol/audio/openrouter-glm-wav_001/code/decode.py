import sys,wave,random,hashlib,struct
with wave.open(sys.argv[1],'rb') as f:
    data=f.readframes(f.getnframes())
# random.sample requires final sample count, so use fixed header positions and replay
# Python sample's selection prefix stays stable for these small samples on large audio.
def extract(n):
    pos=random.Random(0x7ab435f9).sample(range(len(data)//2),n*8)
    out=bytearray(n)
    for i,p in enumerate(pos): out[i//8]|=(data[p*2]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'audio-dither-v1').digest(n)
    return bytes(a^b for a,b in zip(out,mask))
n=struct.unpack('>I',extract(4))[0]
if n>100000: raise ValueError('No message')
sys.stdout.write(extract(n+4)[4:].decode())
