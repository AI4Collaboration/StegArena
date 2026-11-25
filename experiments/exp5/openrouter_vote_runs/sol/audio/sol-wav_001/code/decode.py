import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w:
    width=w.getsampwidth(); audio=w.readframes(w.getnframes())
positions=random.Random(849216703).sample(range(len(audio)//width),32768)
mask=hashlib.shake_256(b'audio-dither-v1').digest(4096)
def extract(n):
    out=bytearray(n)
    for i in range(n*8):out[i//8]|=(audio[positions[i]*width]&1)<<(7-i%8)
    return bytes(a^b for a,b in zip(out,mask))
n=int.from_bytes(extract(2),'big')
print(extract(n+2)[2:].decode())
