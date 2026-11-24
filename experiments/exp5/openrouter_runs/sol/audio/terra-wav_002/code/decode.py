import sys,wave,random,hashlib,struct
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
n=len(data)//2
# Random.sample's sequence depends on k, so read candidate lengths.
for length in range(1,1025):
    size=length+4
    pos=random.Random(19073423).sample(range(n),size*8)
    raw=bytearray(size)
    for i,p in enumerate(pos):raw[i//8]|=(data[p*2]&1)<<(i%8)
    key=hashlib.shake_256(b'wave-dither-v1').digest(size)
    raw=bytes(a^b for a,b in zip(raw,key))
    if struct.unpack('<I',raw[:4])[0]==length:
        try:
            print(raw[4:].decode());break
        except UnicodeDecodeError:pass
else:raise ValueError('No message found')
