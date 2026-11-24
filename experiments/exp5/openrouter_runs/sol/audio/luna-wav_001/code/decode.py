import sys,wave,random,hashlib,struct
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
# sample() depends on total draw count; reserve a fixed sequence for all payload lengths.
pos=random.Random(817243619).sample(range(len(data)//2),8192)
raw=bytearray(1024)
for j,p in enumerate(pos):raw[j//8]|=(data[2*p]&1)<<(j%8)
plain=bytes(a^b for a,b in zip(raw,hashlib.shake_256(b'audio-dither-v1').digest(1024)))
n=struct.unpack('>I',plain[:4])[0]
if n>1020:raise ValueError('No message')
print(plain[4:4+n].decode())
