#!/usr/bin/env python3
import sys, wave, array, random, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(2, 'big') + data
    payload += hashlib.sha256(data).digest()[:4]
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        raw = w.readframes(params.nframes)
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x51A7C0DE)
    # Advance the keyed stream without altering the cover audio.
    for _ in range(len(samples)): rng.getrandbits(1)
    positions = rng.sample(range(len(samples)), len(bits))
    for pos, bit in zip(positions, bits):
        samples[pos] = (samples[pos] & ~1) | bit
    if sys.byteorder != 'little': samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
