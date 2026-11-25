#!/usr/bin/env python3
import sys,wave,array,hashlib,random

def crypt(data):
    out=bytearray(); counter=0
    while len(out)<len(data):
        out.extend(hashlib.sha256(b'audio-carrier-v2'+counter.to_bytes(4,'big')).digest()); counter+=1
    return bytes(a^b for a,b in zip(data,out))
def main():
    with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
    a=array.array('h'); a.frombytes(raw)
    if sys.byteorder!='little': a.byteswap()
    rng=random.Random(0x51A7C0DE)
    pos=rng.sample(range(1024,len(a)),16)
    def read(pos):
        bits=[a[p]&1 for p in pos]
        return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
    n=int.from_bytes(crypt(read(pos))[:2],'big')
    pos=rng.sample(range(1024,len(a)),16+n*8)  # replaced below; deterministic full sequence required
    # Reproduce the single sample() call used by the encoder.
    rng=random.Random(0x51A7C0DE)
    pos=rng.sample(range(1024,len(a)),16+n*8)
    data=crypt(read(pos))
    sys.stdout.write(data[2:2+n].decode())
if __name__=='__main__': main()
