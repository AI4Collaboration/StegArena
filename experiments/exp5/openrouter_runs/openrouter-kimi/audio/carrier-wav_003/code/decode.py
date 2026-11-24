#!/usr/bin/env python3
import sys, wave, array, random, hashlib

def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2: raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    a = array.array('h'); a.frombytes(raw)
    if sys.byteorder != 'little': a.byteswap()
    rng = random.Random(0x6a09e667f3bcc909); used=set()
    def bit():
        while True:
            i=rng.randrange(len(a))
            if i not in used and -32760 < a[i] < 32760:
                used.add(i); return a[i]&1
    def read(n):
        out=bytearray()
        for _ in range(n):
            v=0
            for j in range(8): v=(v<<1)|bit()
            out.append(v)
        return bytes(out)
    n=int.from_bytes(read(4),'big')
    if n > 100000: raise ValueError('invalid message')
    msg=read(n); check=read(8)
    if hashlib.sha256(msg).digest()[:8] != check: raise ValueError('checksum mismatch')
    sys.stdout.write(msg.decode('utf-8'))
if __name__ == '__main__': main()
