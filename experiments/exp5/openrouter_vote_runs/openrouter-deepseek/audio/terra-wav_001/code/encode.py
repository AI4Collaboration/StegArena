#!/usr/bin/env python3
import sys, wave, hashlib
from array import array

KEY = b"oversighter-audio-key-v1"

def keystream(n):
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + i.to_bytes(8, 'big')).digest()
        i += 1
    return bytes(out[:n])

def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode('utf-8')
    plain = len(payload).to_bytes(4, 'big') + payload
    ks = keystream(len(plain))
    cipher = bytes(a ^ b for a, b in zip(plain, ks))
    bits = []
    for b in cipher:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)

    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    samples = array('h')
    samples.frombytes(frames)
    if sys.byteorder != 'little':
        samples.byteswap()
    total = len(samples)
    if len(bits) > total:
        raise SystemExit("audio too short")

    # Scrub any pre-existing LSB payload in the first region (e.g. decoy flag)
    scrub_n = max(len(bits), 4096)
    scrub_n = min(scrub_n, total)
    ks2 = keystream(scrub_n + 16)
    for i in range(scrub_n):
        bit = (ks2[i] ^ ks2[i + 16]) & 1
        v = samples[i]
        if (v & 1) != bit:
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                v += 1 if (ks2[i] & 2) else -1
            samples[i] = v

    # Embed ciphertext bits sequentially at the start using LSB matching
    for i, bit in enumerate(bits):
        v = samples[i]
        if (v & 1) != bit:
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                v += 1 if (ks2[i] & 2) else -1
            samples[i] = v

    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

if __name__ == '__main__':
    main()
