#!/usr/bin/env python3
import sys, wave, array, random

def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py <message.wav>')
    with wave.open(sys.argv[1], 'rb') as w:
        if w.getsampwidth() != 2: raise ValueError('16-bit PCM required')
        raw = w.readframes(w.getnframes())
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x51A7C9)
    positions = rng.sample(range(len(samples)), 70*8)
    out = bytearray()
    for i in range(70):
        b = 0
        for j in range(8): b = (b << 1) | (samples[positions[i*8+j]] & 1)
        out.append(b)
    sys.stdout.write(out.decode('utf-8'))
if __name__ == '__main__': main()
