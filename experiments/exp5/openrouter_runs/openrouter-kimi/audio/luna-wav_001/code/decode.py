import sys,wave,array,hashlib,random
with wave.open(sys.argv[1],'rb') as w: params=w.getparams(); raw=w.readframes(w.getnframes())
a=array.array('h'); a.frombytes(raw); L=16384; AMP=128; ch=params.nchannels
def bit(k):
    rng=random.Random(hashlib.sha256(b'pn-v2'+k.to_bytes(4,'big')).digest())
    off=k*L*ch; score=0
    for j in range(L): score += a[off+j*ch]*(1 if rng.getrandbits(1) else -1)
    return int(score>0)
def get(n): return bytes(sum(bit(k*8+i)<<(7-i) for i in range(8)) for k in range(n))
stream=hashlib.shake_256(b'audio-spread-spectrum-v2').digest(65535)
h=bytes(x^y for x,y in zip(get(6),stream)); assert h[:4]==b'STG2'
n=int.from_bytes(h[4:6],'big'); msg=bytes(x^y for x,y in zip(get(6+n),stream))[6:]
sys.stdout.write(msg.decode())
