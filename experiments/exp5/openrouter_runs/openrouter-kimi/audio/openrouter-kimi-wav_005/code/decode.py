#!/usr/bin/env python3
import sys, wave, array, hashlib

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        samples = array.array('h', w.readframes(w.getnframes()))
    def read(n, offset=0):
        out = bytearray()
        for j in range(n):
            v = 0
            for s in samples[offset + 8*j:offset + 8*j + 8]:
                v = (v << 1) | (s & 1)
            out.append(v)
        return bytes(out)
    if read(5) != b'STEG1':
        raise ValueError('no embedded message')
    n = int.from_bytes(read(2, 40), 'big')
    body = read(7+n)
    if hashlib.sha256(body).digest() != read(32, 8*(7+n)):
        raise ValueError('checksum mismatch')
    print(body[7:].decode())

if __name__ == '__main__':
    main()
