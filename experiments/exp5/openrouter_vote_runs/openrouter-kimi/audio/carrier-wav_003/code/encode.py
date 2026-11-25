#!/usr/bin/env python3
import sys, wave, array, random, hashlib

def main():
    src, secret, dst = sys.argv[1:4]
    payload = secret.encode('utf-8')
    data = len(payload).to_bytes(2, 'big') + payload
    bits = [(b >> (7-j)) & 1 for b in data for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise ValueError('16-bit PCM required')
    samples = array.array('h'); samples.frombytes(raw)
    rng = random.Random(0x6A09E667F3BCC909)
    positions = rng.sample(range(len(samples)), len(bits))
    for pos, bit in zip(positions, bits):
        samples[pos] = (samples[pos] & ~1) | bit
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
