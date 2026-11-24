import sys, wave, random, hashlib
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
    data=w.readframes(w.getnframes())
# random.sample's output depends on sample size; use a fixed-size position schedule.
r=random.Random(0x7f12731094aabde8)
positions=r.sample(range(len(data)//2), 65536*8)
mask=hashlib.shake_256(b'audio spread mask v1').digest(65536)
def get(n):
    b=bytearray(n)
    for j in range(n*8): b[j//8]|=(data[positions[j]*2]&1)<<(7-j%8)
    return bytes(x^y for x,y in zip(b,mask))
length=int.from_bytes(get(2),'big')
print(get(length+2)[2:].decode())
