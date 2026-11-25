#!/usr/bin/env python3
import sys, wave, struct, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = struct.pack('>H', len(data)) + data + hashlib.sha256(data).digest()[:4]
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src, 'rb') as w:
        params, raw = w.getparams(), w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise ValueError('16-bit PCM required')
    samples = bytearray(raw)
    count = len(samples)//2
    if len(bits) > count:
        raise ValueError('message too large')
    # A fixed, non-secret-dependent set of widely separated samples.
    positions = [count//4 + i*37 for i in range(len(bits))]
    for pos, bit in zip(positions, bits):
        i = pos*2
        samples[i] = (samples[i] & 0xfe) | bit
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples)

if __name__ == '__main__':
    main()
