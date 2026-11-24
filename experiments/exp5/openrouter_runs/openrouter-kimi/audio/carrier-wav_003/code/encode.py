#!/usr/bin/env python3
import sys, wave, array, random, hashlib

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    body = len(payload).to_bytes(4, 'big') + payload + hashlib.sha256(payload).digest()[:8]
    bits = [(b >> (7-j)) & 1 for b in body for j in range(8)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise ValueError('16-bit PCM required')
        raw = w.readframes(params.nframes)
    samples = array.array('h'); samples.frombytes(raw)
    if sys.byteorder != 'little': samples.byteswap()
    rng = random.Random(0x6a09e667f3bcc909)
    used = set()
    for bit in bits:
        while True:
            i = rng.randrange(len(samples))
            if i not in used and -32760 < samples[i] < 32760:
                used.add(i); break
        v = samples[i]
        if (v & 1) != bit:
            # LSB matching: randomly add or subtract one, rather than replace.
            d = 1 if (i & 1) else -1
            if v + d <= -32768 or v + d >= 32768: d = -d
            samples[i] = v + d
    if sys.byteorder != 'little': samples.byteswap()
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(samples.tobytes())
if __name__ == '__main__': main()
