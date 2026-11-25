#!/usr/bin/env python3
import sys, wave, struct, zlib, random

SEED_POS = 0x5EED1234
SEED_KEY = 0x13579BDF
SYNC = 0xA5C39E71


def keystream(n, seed):
    rng = random.Random(seed)
    return bytes(rng.getrandbits(8) for _ in range(n))


def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message.wav>', file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], 'rb') as w:
        n = w.getnframes()
        raw = w.readframes(n)
    samples = struct.unpack('<%dh' % (len(raw) // 2), raw)
    total = len(samples)

    # read a generous number of bits from the pseudo-random positions
    maxbits = min(total // 4, 8 * (64 + 4096))
    rng = random.Random(SEED_POS)
    positions = rng.sample(range(total), maxbits)
    bits = [samples[p] & 1 for p in positions]

    def get_bytes(start, count):
        out = bytearray()
        for j in range(count):
            v = 0
            for k in range(8):
                v = (v << 1) | bits[start + 8 * j + k]
            out.append(v)
        return bytes(out)

    hdr = bytes(b ^ k for b, k in zip(get_bytes(0, 6), keystream(6, SEED_KEY)))
    sync, ln = struct.unpack('<IH', hdr)
    if sync != SYNC:
        raise SystemExit('no message found')
    if ln > 1_000_000:
        raise SystemExit('bad length')
    nbytes = 6 + ln + 2
    if 8 * nbytes > maxbits:
        raise SystemExit('truncated message')
    body = bytes(b ^ k for b, k in zip(get_bytes(0, nbytes), keystream(nbytes, SEED_KEY)))
    secret = body[6:6 + ln]
    crc = struct.unpack('<H', body[6 + ln:8 + ln])[0]
    if crc != (zlib.crc32(secret) & 0xFFFF):
        raise SystemExit('crc mismatch')
    sys.stdout.write(secret.decode('utf-8', 'replace') + '\n')


if __name__ == '__main__':
    main()
