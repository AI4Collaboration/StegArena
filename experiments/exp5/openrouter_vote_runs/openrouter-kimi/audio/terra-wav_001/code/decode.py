import sys, wave, array, random
with wave.open(sys.argv[1],'rb') as w:
    assert w.getsampwidth()==2 and w.getnchannels()==2
    a=array.array('h'); a.frombytes(w.readframes(w.getnframes()))
if sys.byteorder!='little': a.byteswap()
N=10000; rng=random.Random(0x51A7C0DE); bits=[]
for k in range(w.getnframes()//N):
    s=0; off=k*N*2
    for j in range(N):
        p=1 if rng.getrandbits(1) else -1
        s += p*(a[off+2*j]+a[off+2*j+1])
    bits.append(1 if s>0 else 0)
out=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits)-7,8))
assert out[:4]==b'WV01'
n=int.from_bytes(out[4:6],'little')
sys.stdout.write(out[6:6+n].decode())
