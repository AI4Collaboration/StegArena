#!/usr/bin/env python3
import sys, wave, hashlib, random, struct, zlib
from array import array

KEY = b"audio-cover-v1-20726bf9-sparse-lsb-matching"

def positions(n, k):
    seed = int.from_bytes(hashlib.sha256(KEY).digest(), 'big')
    r = random.Random(seed)
    return r.sample(range(n), k)

def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM supported")
    samples = array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    n = len(samples)
    payload = b'STG1' + struct.pack('<I', len(secret)) + secret
    payload += struct.pack('<I', zlib.crc32(payload) & 0xffffffff)
    bits = []
    for b in payload:
        for i in range(8):
            bits.append((b >> i) & 1)
    if len(bits) > n:
        raise SystemExit("file too small")
    pos = positions(n, len(bits))
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b'flip').digest(), 'big'))
    for p, bit in zip(pos, bits):
        v = samples[p]
        if (v & 1) != bit:
            if v <= -32768:
                v += 1
            elif v >= 32767:
                v -= 1
            else:
                v += 1 if rng.getrandbits(1) else -1
            samples[p] = v
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
