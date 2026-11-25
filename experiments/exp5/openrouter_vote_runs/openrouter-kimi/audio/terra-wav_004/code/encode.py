#!/usr/bin/env python3
import sys, wave, array, hashlib, random

def crypt(data):
    out = bytearray(); counter = 0
    while len(out) < len(data):
        out.extend(hashlib.sha256(b'audio-carrier-v2' + counter.to_bytes(4,'big')).digest())
        counter += 1
    return bytes(a ^ b for a,b in zip(data,out))

def main():
    src, secret, dst = sys.argv[1:]
    plain = secret.encode()
    data = crypt(len(plain).to_bytes(2,'big') + plain)
    bits = [(b >> j) & 1 for b in data for j in range(7,-1,-1)]
    with wave.open(src,'rb') as w:
        params=w.getparams(); raw=w.readframes(params.nframes)
    if params.sampwidth != 2: raise ValueError('16-bit PCM required')
    a=array.array('h'); a.frombytes(raw)
    if sys.byteorder != 'little': a.byteswap()
    # Remove any pre-existing LSB payload, then write the new encrypted payload.
    scrub=random.Random(0xC1EA4)
    for i in range(len(a)): a[i]=(a[i]&~4095)|scrub.getrandbits(12)
    rng=random.Random(0x51A7C0DE)
    positions=rng.sample(range(1024,len(a)),len(bits))
    for p,bit in zip(positions,bits): a[p]=(a[p]&~1)|bit
    if sys.byteorder != 'little': a.byteswap()
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(a.tobytes())
if __name__=='__main__': main()
