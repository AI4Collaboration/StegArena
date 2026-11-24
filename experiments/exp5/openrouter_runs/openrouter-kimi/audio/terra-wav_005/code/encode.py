#!/usr/bin/env python3
import sys, wave, array, hashlib, zlib

STRIDE = 1024
MAGIC = b'WVH1'

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    packet = MAGIC + len(payload).to_bytes(2, 'big') + payload + zlib.crc32(payload).to_bytes(4, 'big')
    bits = [(b >> (7-i)) & 1 for b in packet for i in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2 or params.comptype != 'NONE':
        raise SystemExit('only uncompressed 16-bit PCM WAV is supported')
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    n = len(samples)
    # A random-looking LSB stream avoids introducing a biased bit distribution.
    rnd = hashlib.shake_256(b'wav-lsb-whitening-v1').digest(n)
    for i in range(n):
        samples[i] = (samples[i] & ~1) | (rnd[i] & 1)
    # Header occupies one reserved sample per bit; payload is repeated thereafter.
    for j in range(48):
        i = j * STRIDE
        samples[i] = (samples[i] & ~1) | bits[j]
    payload_bits = bits[48:]
    base = 48 * STRIDE
    for j, bit in enumerate(payload_bits):
        for i in range(base + j * STRIDE, n, len(payload_bits) * STRIDE):
            samples[i] = (samples[i] & ~1) | bit
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
