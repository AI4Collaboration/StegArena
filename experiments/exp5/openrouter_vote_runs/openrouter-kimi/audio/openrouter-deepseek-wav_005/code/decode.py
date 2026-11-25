#!/usr/bin/env python3
import sys, wave, array, random, hashlib

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    seed = int.from_bytes(hashlib.sha256(b'audio-message-v1').digest()[:8], 'big')
    rng = random.Random(seed)
    positions = rng.sample(range(len(samples)), 16 + 1024*8)
    n = 0
    for pos in positions[:16]:
        n = (n << 1) | (samples[pos] & 1)
    positions = positions[16:16+n*8]
    out = bytearray()
    for i in range(n):
        b = 0
        for pos in positions[i*8:(i+1)*8]:
            b = (b << 1) | (samples[pos] & 1)
        out.append(b)
    sys.stdout.write(out.decode('utf-8'))

if __name__ == '__main__':
    main()
