#!/usr/bin/env python3
"""Sparse LSB audio steganography encoder (stdlib only)."""
import sys, wave, struct, random, hashlib

MAGIC = b'STG1'
SEED = 0x5A17C0DE

def positions(n, count):
    rng = random.Random(SEED)
    return rng.sample(range(n), count)

def main():
    if len(sys.argv) != 4:
        sys.exit('usage: encode.py <input.wav> <secret> <output.wav>')
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        frames = w.readframes(params.nframes)
    if params.sampwidth != 2:
        sys.exit('only 16-bit PCM supported')
    n = len(frames) // 2
    samples = list(struct.unpack('<%dh' % n, frames))
    data = secret.encode('utf-8')
    payload = MAGIC + struct.pack('>I', len(data)) + data
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    # 3-fold repetition for robustness
    reps = 3
    total = len(bits) * reps
    if total > n:
        sys.exit('audio too short')
    pos = positions(n, total)
    for k, bit in enumerate(bits):
        for r in range(reps):
            idx = pos[k * reps + r]
            samples[idx] = (samples[idx] & ~1) | bit
    out = struct.pack('<%dh' % n, *samples)
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(out)

if __name__ == '__main__':
    main()
