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
        vals = samples[offset:offset+n*8]
        return bytes(sum((vals[j*8+i] & 1) << i for i in range(8)) for j in range(n))
    header = read(7)
    if header[:6] != b'STEG1\0':
        raise ValueError('no embedded message')
    n = int.from_bytes(header[6:], 'little')
    payload = read(8+n+32)
    body, digest = payload[:-32], payload[-32:]
    if hashlib.sha256(body).digest() != digest:
        raise ValueError('invalid embedded message')
    print(body[8:].decode())

if __name__ == '__main__':
    main()
