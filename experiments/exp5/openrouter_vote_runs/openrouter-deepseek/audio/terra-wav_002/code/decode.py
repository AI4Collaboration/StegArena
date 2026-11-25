#!/usr/bin/env python3
"""Recover the secret hidden by encode.py."""
import sys, wave, array
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from stegolib import unpack_payload, positions, bytes_of

MAX_BITS = 1 << 16


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        return 2
    with wave.open(sys.argv[1], 'rb') as w:
        raw = w.readframes(w.getnframes())
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder == 'big':
        samples.byteswap()
    N = len(samples)

    # Header is 6 bytes (magic + length); read it first, then the body.
    hdr_bits = 6 * 8
    pos = positions(b'pos', hdr_bits, N)
    hdr = bytes_of([samples[p] & 1 for p in pos])
    from stegolib import _stream, MAGIC
    import struct
    ks = _stream(b'xor', 6)
    hdr = bytes(a ^ b for a, b in zip(hdr, ks))
    if hdr[:4] != MAGIC:
        raise SystemExit("no payload found")
    n = struct.unpack('<H', hdr[4:6])[0]
    total = 6 + n
    pos = positions(b'pos', total * 8, N)
    raw_payload = bytes_of([samples[p] & 1 for p in pos])
    secret = unpack_payload(raw_payload)
    sys.stdout.write(secret.decode('utf-8') + "\n")
    return 0


if __name__ == '__main__':
    sys.exit(main())
