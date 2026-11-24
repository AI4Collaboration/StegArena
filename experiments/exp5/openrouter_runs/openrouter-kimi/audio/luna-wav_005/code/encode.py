#!/usr/bin/env python3
import sys, wave, array, random, hashlib, struct

def stream(key, n):
    out=bytearray(); c=0
    while len(out)<n:
        out.extend(hashlib.sha256(key+struct.pack('>I',c)).digest()); c+=1
    return out[:n]

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst=sys.argv[1:]
    data=secret.encode('utf-8')
    if len(data)>65535: raise ValueError('secret too long')
    plain=struct.pack('>H',len(data))+data
    mask=stream(b'audio-stego-whitening-v1',len(plain))
    payload=bytes(a^b for a,b in zip(plain,mask))
    bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
    with wave.open(src,'rb') as w:
        params=w.getparams()
        if params.sampwidth!=2: raise ValueError('16-bit PCM required')
        raw=w.readframes(params.nframes)
    samples=array.array('h'); samples.frombytes(raw)
    if sys.byteorder!='little': samples.byteswap()
    rng=random.Random(0x6a09e667f3bcc909)
    # Deterministic sample without replacement, widely dispersed through the recording.
    positions=rng.sample(range(len(samples)),len(bits))
    for pos,bit in zip(positions,bits):
        v=samples[pos]
        if (v&1)!=bit:
            if v==32767: v-=1
            elif v==-32768: v+=1
            elif rng.getrandbits(1): v+=1
            else: v-=1
            samples[pos]=v
    if sys.byteorder!='little': samples.byteswap()
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())
if __name__=='__main__': main()
