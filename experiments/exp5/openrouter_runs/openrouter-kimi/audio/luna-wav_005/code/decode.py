#!/usr/bin/env python3
import sys, wave, array, random, hashlib, struct

def stream(key,n):
    out=bytearray(); c=0
    while len(out)<n:
        out.extend(hashlib.sha256(key+struct.pack('>I',c)).digest()); c+=1
    return out[:n]

def getbits(samples, positions):
    return [samples[p]&1 for p in positions]
def pack(bits):
    return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1],'rb') as w:
        if w.getsampwidth()!=2: raise ValueError('16-bit PCM required')
        raw=w.readframes(w.getnframes())
    samples=array.array('h'); samples.frombytes(raw)
    if sys.byteorder!='little': samples.byteswap()
    rng=random.Random(0x6a09e667f3bcc909)
    pos=rng.sample(range(len(samples)),16)
    n=struct.unpack('>H',bytes(a^b for a,b in zip(pack(getbits(samples,pos)),stream(b'audio-stego-whitening-v1',2))))[0]
    total=2+n
    if total>65537: raise ValueError('invalid payload')
    positions=pos+rng.sample([],0) if False else None
    # Recreate the single original sample sequence (sample() consumes state once).
    rng=random.Random(0x6a09e667f3bcc909)
    positions=rng.sample(range(len(samples)),total*8)
    cipher=pack(getbits(samples,positions))
    mask=stream(b'audio-stego-whitening-v1',len(cipher))
    plain=bytes(a^b for a,b in zip(cipher,mask))
    sys.stdout.write(plain[2:].decode('utf-8'))
if __name__=='__main__': main()
