#!/usr/bin/env python3
import sys, wave, array, random, struct, zlib, hashlib

def crypt(data):
    out = bytearray()
    for i in range((len(data)+31)//32):
        out.extend(hashlib.sha256(b'audio-message-key-7f31' + struct.pack('>I',i)).digest())
    return bytes(a^b for a,b in zip(data,out))

def main():
    src, secret, dst = sys.argv[1:]
    msg = secret.encode()
    plain = struct.pack('>H',len(msg)) + msg + struct.pack('>I',zlib.crc32(msg))
    payload = crypt(plain)
    bits = [(b>>i)&1 for b in payload for i in range(7,-1,-1)]
    with wave.open(src,'rb') as w:
        params=w.getparams(); raw=w.readframes(w.getnframes())
    if params.sampwidth != 2: raise ValueError('16-bit PCM required')
    s=array.array('h');s.frombytes(raw)
    if sys.byteorder!='little':s.byteswap()
    rng=random.Random(0x6a913f27)
    positions=rng.sample(range(len(s)),len(bits))
    for p,b in zip(positions,bits):s[p]=(s[p]&~1)|b
    if sys.byteorder!='little':s.byteswap()
    with wave.open(dst,'wb') as w:w.setparams(params);w.writeframes(s.tobytes())
if __name__=='__main__':main()
