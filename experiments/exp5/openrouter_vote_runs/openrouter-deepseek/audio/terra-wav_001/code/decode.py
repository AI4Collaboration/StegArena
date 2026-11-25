#!/usr/bin/env python3
import sys, wave, hashlib
from array import array

KEY = b"oversighter-audio-key-v1"

def keystream(n):
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + i.to_bytes(8, 'big')).digest()
        i += 1
    return bytes(out[:n])

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], 'rb') as w:
        frames = w.readframes(w.getnframes())
    samples = array('h')
    samples.frombytes(frames)
    if sys.byteorder != 'little':
        samples.byteswap()
    total = len(samples)
    # read first 4 bytes (32 bits) to get length
    bits = [samples[i] & 1 for i in range(32)]
    cb = bytearray()
    for i in range(0, 32, 8):
        b = 0
        for bit in bits[i:i+8]:
            b = (b << 1) | bit
        cb.append(b)
    ks = keystream(4)
    n = int.from_bytes(bytes(a ^ b for a, b in zip(cb, ks)), 'big')
    if n < 0 or n > total // 8:
        raise SystemExit("invalid payload length")
    total_bits = 32 + n * 8
    bits = [samples[i] & 1 for i in range(total_bits)]
    cb = bytearray()
    for i in range(0, total_bits, 8):
        b = 0
        for bit in bits[i:i+8]:
            b = (b << 1) | bit
        cb.append(b)
    ks = keystream(len(cb))
    plain = bytes(a ^ b for a, b in zip(cb, ks))
    sys.stdout.write(plain[4:].decode('utf-8'))
    sys.stdout.write('\n')

if __name__ == '__main__':
    main()
