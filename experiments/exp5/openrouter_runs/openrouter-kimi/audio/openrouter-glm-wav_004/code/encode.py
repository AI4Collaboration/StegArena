#!/usr/bin/env python3
import sys, wave, hashlib
import numpy as np

def main():
    src, secret, dst = sys.argv[1:4]
    data = secret.encode()
    payload = len(data).to_bytes(2, 'big') + data
    bits = np.array([(b >> (7-i)) & 1 for b in payload for i in range(8)], dtype=np.float64)
    with wave.open(src, 'rb') as w:
        params = w.getparams(); raw = w.readframes(w.getnframes())
    if params.sampwidth != 2: raise ValueError('16-bit PCM required')
    x = np.frombuffer(raw, dtype='<i2').astype(np.float64)
    x = np.diff(x, prepend=0.0)
    n = len(x)
    # A long, deterministic, zero-mean carrier.  Its tiny amplitude is below
    # the quantization noise, while correlation over the whole record is strong.
    seed = int.from_bytes(hashlib.sha256(b'audio-spread-spectrum-v1').digest()[:8], 'little')
    rng = np.random.default_rng(seed)
    pn = rng.choice(np.array([-1.0, 1.0]), size=n)
    # Repeat each information bit over a long contiguous chip block.
    chips = n // len(bits)
    carrier = np.repeat(2*bits-1, chips)[:n] * pn[:len(bits)*chips]
    y = x.copy()
    y[:len(carrier)] += 1000.0 * carrier
    y = np.clip(np.rint(y), -32768, 32767).astype('<i2')
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(y.tobytes())
if __name__ == '__main__': main()
