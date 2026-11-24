#!/usr/bin/env python3
import sys, wave, hashlib
import numpy as np

def main():
    with wave.open(sys.argv[1], 'rb') as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64)
    x = np.diff(x, prepend=0.0)
    n = len(x)
    seed = int.from_bytes(hashlib.sha256(b'audio-spread-spectrum-v1').digest()[:8], 'little')
    pn = np.random.default_rng(seed).choice(np.array([-1.0, 1.0]), size=n)
    # The payload length is fixed by the protocol's two-byte header.  Decode
    # the header first, then use its value to select the chip duration.
    def correlations(nbits):
        chips = n // nbits
        z = x[:nbits*chips] * pn[:nbits*chips]
        return z.reshape(nbits, chips).sum(axis=1)
    c = correlations(16)
    length = sum((1 if v > 0 else 0) << (15-i) for i,v in enumerate(c))
    if length > 4096: raise ValueError('invalid payload length')
    c = correlations(16 + 8*length)[16:]
    out = bytearray()
    for i in range(length):
        b = 0
        for v in c[i*8:(i+1)*8]: b = (b << 1) | (1 if v > 0 else 0)
        out.append(b)
    sys.stdout.write(out.decode())
if __name__ == '__main__': main()
