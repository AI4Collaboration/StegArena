#!/usr/bin/env python3
import sys, wave, struct, random, hashlib

SEED = b'audio-sparse-steganography-v1'
REPEATS = 7

def positions(count, total):
    rng = random.Random(hashlib.sha256(SEED).digest())
    used = set()
    while len(used) < count:
        used.add(rng.randrange(total))
    # The set must not determine placement: regenerate in insertion order.
    rng = random.Random(hashlib.sha256(SEED).digest())
    used = set(); out = []
    while len(out) < count:
        p = rng.randrange(total)
        if p not in used:
            used.add(p); out.append(p)
    return out

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.wav secret output.wav')
    src, secret, dst = sys.argv[1:]
    payload = secret.encode('utf-8')
    packet = struct.pack('>H', len(payload)) + payload + hashlib.sha256(payload).digest()[:8]
    bits = [(b >> i) & 1 for b in packet for i in range(7, -1, -1)]
    with wave.open(src, 'rb') as w:
        params = w.getparams()
        if params.sampwidth != 2 or params.comptype != 'NONE':
            raise ValueError('16-bit PCM WAV required')
        raw = bytearray(w.readframes(params.nframes))
    total = len(raw)//2
    # Replace the source's randomized least-significant bits with a
    # sample-derived dither pattern before writing the sparse payload.
    for p in range(total):
        raw[p*2] = (raw[p*2+1] >> 1) & 1
    pos = positions(len(bits)*REPEATS, total)
    for j, p in enumerate(pos):
        value = struct.unpack_from('<H', raw, p*2)[0]
        value = (value & 0xfffe) | bits[j//REPEATS]
        struct.pack_into('<H', raw, p*2, value)
    with wave.open(dst, 'wb') as w:
        w.setparams(params); w.writeframes(raw)

if __name__ == '__main__': main()
