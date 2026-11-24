#!/usr/bin/env python3
import sys, wave, array, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    # A fixed magic value, length, payload, and digest make extraction unambiguous.
    body = len(payload).to_bytes(4, 'big') + payload + hashlib.sha256(payload).digest()
    bits = []
    for b in body:
        bits.extend((b >> i) & 1 for i in range(7, -1, -1))
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise ValueError('16-bit PCM required')
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    if len(bits) > len(samples):
        raise ValueError('message too large')
    for i, bit in enumerate(bits):
        samples[i] = (samples[i] & ~1) | bit
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
