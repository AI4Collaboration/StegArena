#!/usr/bin/env python3
import sys, wave, array, random, hashlib

def main():
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2: raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x51A7C0DE)
    for _ in range(len(samples)): rng.getrandbits(1)
    # Length is the first two bytes, followed by the message and checksum.
    positions = rng.sample(range(len(samples)), 16)
    n = 0
    for pos in positions: n = (n << 1) | (samples[pos] & 1)
    total = 2 + n + 4
    positions = rng.sample(range(len(samples)), total * 8) if False else None
    # random.sample cannot be resumed incrementally, so reproduce the full draw.
    rng = random.Random(0x51A7C0DE)
    for _ in range(len(samples)): rng.getrandbits(1)
    positions = rng.sample(range(len(samples)), total * 8)
    out = bytearray()
    for i in range(0, len(positions), 8):
        b = 0
        for pos in positions[i:i+8]: b = (b << 1) | (samples[pos] & 1)
        out.append(b)
    msg = bytes(out[2:2+n])
    if hashlib.sha256(msg).digest()[:4] != out[2+n:]: raise ValueError('checksum mismatch')
    sys.stdout.write(msg.decode('utf-8'))
if __name__ == '__main__': main()
