#!/usr/bin/env python3
import sys, wave, array, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = b'STEG1' + len(secret.encode()).to_bytes(2, 'big') + secret.encode()
    payload += hashlib.sha256(payload).digest()
    bits = [(b >> i) & 1 for b in payload for i in range(7, -1, -1)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        samples = array.array('h', w.readframes(params.nframes))
    if len(bits) > len(samples):
        raise ValueError('message too long')
    for i, bit in enumerate(bits):
        samples[i] = (samples[i] & ~1) | bit
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
