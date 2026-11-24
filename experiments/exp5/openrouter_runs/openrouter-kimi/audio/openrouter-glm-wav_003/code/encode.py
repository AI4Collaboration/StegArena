#!/usr/bin/env python3
import sys, wave, array, random

def main():
    if len(sys.argv) != 4: raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams(); raw = w.readframes(params.nframes)
    if params.sampwidth != 2: raise ValueError('16-bit PCM required')
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x51A7C9)
    positions = rng.sample(range(len(samples)), len(bits))
    for pos, bit in zip(positions, bits): samples[pos] = (samples[pos] & ~1) | bit
    if sys.byteorder != 'little': samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
