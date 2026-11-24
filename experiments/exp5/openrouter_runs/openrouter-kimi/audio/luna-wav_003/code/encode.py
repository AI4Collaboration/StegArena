#!/usr/bin/env python3
import sys, wave, array, hashlib, random

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    if len(data) > 65535: raise ValueError('secret too long')
    payload = len(data).to_bytes(2,'big') + data + hashlib.sha256(data).digest()
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    with wave.open(src,'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2: raise ValueError('16-bit PCM required')
        raw = w.readframes(params.nframes)
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    n = len(samples)
    if len(bits) > n: raise ValueError('audio too short')
    rng = random.Random(0x51A7)
    for k, bit in enumerate(bits):
        i = (k * n) // len(bits)
        if (samples[i] & 1) != bit:
            x = samples[i]
            if x == 32767: x -= 1
            elif x == -32768: x += 1
            else: x += 1 if rng.getrandbits(1) else -1
            samples[i] = x
    if sys.byteorder != 'little': samples.byteswap()
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
