#!/usr/bin/env python3
import sys, wave, array, random, hashlib

MAGIC = b'AUDSTG1\0'
CAPACITY = 4096
SEED = 0x51A7C3

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    if len(payload) > 255:
        raise ValueError('secret too long')
    packet = MAGIC + bytes([len(payload)]) + payload + hashlib.sha256(payload).digest()
    bits = [(b >> (7-j)) & 1 for b in packet for j in range(8)]
    if len(bits) > CAPACITY:
        raise ValueError('message exceeds capacity')
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(params.nframes)
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    positions = random.Random(SEED).sample(range(len(samples)), CAPACITY)
    for pos, bit in zip(positions, bits):
        samples[pos] = (samples[pos] & ~1) | bit
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
