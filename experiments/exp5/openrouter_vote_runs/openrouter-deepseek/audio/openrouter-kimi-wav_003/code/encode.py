#!/usr/bin/env python3
"""Hide a secret in the least-significant bits of a 16-bit PCM WAV file.

The payload is scrambled with a keystream and written to pseudo-randomly
chosen sample positions spread over the whole file, so no local structure
(ASCII magic, header-adjacent bits, ...) is visible.
"""
import sys, wave, struct, zlib, random

SEED_POS = 0x5EED1234
SEED_KEY = 0x13579BDF
SYNC = 0xA5C39E71          # 32-bit sync word (scrambled along with the rest)


def keystream(n, seed):
    rng = random.Random(seed)
    return bytes(rng.getrandbits(8) for _ in range(n))


def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input.wav> <secret> <output.wav>', file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    with wave.open(inp, 'rb') as w:
        params = w.getparams()
        n = w.getnframes()
        raw = w.readframes(n)
    if params.sampwidth != 2:
        raise SystemExit('only 16-bit PCM supported')
    samples = list(struct.unpack('<%dh' % (len(raw) // 2), raw))
    total = len(samples)

    body = struct.pack('<IH', SYNC, len(secret)) + secret
    body += struct.pack('<H', zlib.crc32(secret) & 0xFFFF)
    body = bytes(b ^ k for b, k in zip(body, keystream(len(body), SEED_KEY)))
    bits = [(b >> i) & 1 for b in body for i in range(7, -1, -1)]

    if len(bits) > total // 4:
        raise SystemExit('audio too short')
    rng = random.Random(SEED_POS)
    positions = rng.sample(range(total), len(bits))

    for pos, bit in zip(positions, bits):
        v = samples[pos]
        if (v & 1) != bit:
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                v += 1 if rng.getrandbits(1) else -1
            samples[pos] = v

    out = struct.pack('<%dh' % total, *samples)
    with wave.open(outp, 'wb') as w:
        w.setparams(params)
        w.writeframes(out)


if __name__ == '__main__':
    main()
