import sys, wave, array, random, zlib
w=wave.open(sys.argv[1],'rb'); raw=w.readframes(w.getnframes()); w.close()
a=array.array('h'); a.frombytes(raw); n=len(a); rep=64
r=random.Random(0x51A7E)
for i in range(n): r.getrandbits(1)
pos=list(range(n)); r.shuffle(pos)
def getbits(count):
    return [__import__('functools').reduce(int.__xor__,(a[k]&1 for k in pos[j*rep:(j+1)*rep]),0) for j in range(count)]
def pack(bits):
    return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
h=pack(getbits(48))
if h[:4] != b'WV01': raise SystemExit('no message')
ln=int.from_bytes(h[4:6],'big'); p=pack(getbits((10+ln)*8))[6:10+ln]
msg,crc=p[:-4],int.from_bytes(p[-4:],'big')
if zlib.crc32(msg)!=crc: raise SystemExit('bad message')
sys.stdout.write(msg.decode())
