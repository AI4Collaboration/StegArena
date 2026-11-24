#!/usr/bin/env python3
import sys, wave, array, hashlib

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    def read_bytes(n, offset=0):
        out = bytearray()
        for j in range(n):
            b = 0
            for k in range(8):
                b = (b << 1) | (samples[offset + j * 8 + k] & 1)
            out.append(b)
        return bytes(out)
    n = int.from_bytes(read_bytes(4), 'big')
    if n > 1000000 or 32 + 8 * (n + 32) > len(samples):
        raise ValueError('invalid embedded message')
    body = read_bytes(n + 32, 32)
    message, digest = body[:-32], body[-32:]
    if hashlib.sha256(message).digest() != digest:
        raise ValueError('embedded message failed integrity check')
    sys.stdout.write(message.decode('utf-8'))

if __name__ == '__main__':
    main()
