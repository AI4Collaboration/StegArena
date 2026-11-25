#!/usr/bin/env python3
import sys, wave, array, hashlib, struct, random
MAGIC=b'WAVS'; REPS=16; SEED=0x51A7E

def positions(count, total):
    rng=random.Random(SEED); used=set()
    for _ in range(count):
        while True:
            p=rng.randrange(total)
            if p not in used:
                used.add(p); yield p; break

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src,secret,dst=sys.argv[1:]; payload=secret.encode()
    packet=MAGIC+struct.pack('>I',len(payload))+payload+hashlib.sha256(payload).digest()
    bits=[(b>>i)&1 for b in packet for i in range(7,-1,-1)]
    with wave.open(src,'rb') as w:
        params=w.getparams()
        if params.sampwidth!=2: raise ValueError('16-bit PCM WAV required')
        raw=w.readframes(params.nframes)
    a=array.array('h'); a.frombytes(raw)
    if sys.byteorder!='little': a.byteswap()
    needed=len(bits)*REPS
    if needed>len(a): raise ValueError('message too long')
    for p,bit in zip(positions(needed,len(a)),(b for b in bits for _ in range(REPS))):
        a[p]=(a[p]&~1)|bit
    if sys.byteorder!='little': a.byteswap()
    with wave.open(dst,'wb') as w: w.setparams(params); w.writeframes(a.tobytes())
if __name__=='__main__': main()
