#!/usr/bin/env python3
import sys,wave,array,hashlib,struct,random
MAGIC=b'WAVS'; REPS=16; SEED=0x51A7E

def main():
    with wave.open(sys.argv[1],'rb') as w:
        if w.getsampwidth()!=2: raise ValueError('16-bit PCM WAV required')
        raw=w.readframes(w.getnframes())
    a=array.array('h'); a.frombytes(raw)
    if sys.byteorder!='little': a.byteswap()
    rng=random.Random(SEED); used=set(); vals=[]
    def bit():
        votes=0
        for _ in range(REPS):
            while True:
                p=rng.randrange(len(a))
                if p not in used: used.add(p); break
            votes+=a[p]&1
        return int(votes*2>REPS)
    def get(n):
        out=bytearray()
        for _ in range(n):
            v=0
            for _ in range(8): v=(v<<1)|bit()
            out.append(v)
        return bytes(out)
    if get(4)!=MAGIC: raise ValueError('no embedded message')
    n=struct.unpack('>I',get(4))[0]; data=get(n+32); payload,digest=data[:n],data[n:]
    if hashlib.sha256(payload).digest()!=digest: raise ValueError('corrupt message')
    sys.stdout.write(payload.decode())
if __name__=='__main__': main()
