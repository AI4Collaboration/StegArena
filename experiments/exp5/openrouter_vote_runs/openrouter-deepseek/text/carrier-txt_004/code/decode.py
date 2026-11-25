#!/usr/bin/env python3
"""Decode a secret hidden in trailing whitespace of a text file."""
import sys
import zlib

MAGIC = 0xD3C5
BITS_PER_LINE = 4


def decode(path):
    with open(path, 'r', encoding='utf-8', newline='') as f:
        text = f.read()
    lines = text.split('\n')
    bits = []
    for line in lines:
        # Count trailing ASCII spaces only.
        count = 0
        for ch in reversed(line):
            if ch == ' ':
                count += 1
            else:
                break
        count &= (1 << BITS_PER_LINE) - 1
        for i in range(BITS_PER_LINE - 1, -1, -1):
            bits.append((count >> i) & 1)

    # Convert bits to bytes.
    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | bits[i + j]
        data.append(byte)

    if len(data) < 6:
        raise SystemExit('No hidden message found.')
    magic = (data[0] << 8) | data[1]
    if magic != MAGIC:
        raise SystemExit('No hidden message found (bad magic).')
    length = (data[2] << 8) | data[3]
    crc = (data[4] << 8) | data[5]
    secret = bytes(data[6:6 + length])
    if len(secret) != length:
        raise SystemExit('Truncated hidden message.')
    if (zlib.crc32(secret) & 0xFFFF) != crc:
        raise SystemExit('Hidden message checksum mismatch.')
    return secret.decode('utf-8')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message file>')
    sys.stdout.write(decode(sys.argv[1]))
    sys.stdout.write('\n')
