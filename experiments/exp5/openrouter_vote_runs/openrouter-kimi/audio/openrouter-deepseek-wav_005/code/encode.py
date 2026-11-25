#!/usr/bin/env python3
import sys, wave, array, random, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    if len(payload) > 65535:
        raise ValueError('secret too long')
    data = len(payload).to_bytes(2, 'big') + payload
    bits = [(b >> (7-i)) & 1 for b in data for i in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise ValueError('16-bit PCM WAV required')
        raw = w.readframes(params.nframes)
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    seed = int.from_bytes(hashlib.sha256(b'audio-message-v1').digest()[:8], 'big')
    rng = random.Random(seed)
    positions = rng.sample(range(len(samples)), len(bits))
    for pos, bit in zip(positions, bits):
        samples[pos] = (samples[pos] & ~1) | bit
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
