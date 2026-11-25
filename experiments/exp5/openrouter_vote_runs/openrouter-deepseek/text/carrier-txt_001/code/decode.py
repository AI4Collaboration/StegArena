#!/usr/bin/env python3
"""Recover a secret hidden in the line-wrap lengths of a text file."""
import sys

MAGIC = 0xD3C5
BPL = 3
MOD = 1 << BPL


def crc16(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def bits_to_int(bits):
    v = 0
    for b in bits:
        v = (v << 1) | b
    return v


def extract_bits(text):
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    bits = []
    for line in text.split('\n'):
        line = line.rstrip()
        if not line:
            continue
        v = len(line) % MOD
        bits.extend((v >> i) & 1 for i in range(BPL - 1, -1, -1))
    return bits


def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message file>', file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], 'r', encoding='utf-8', newline='') as f:
        text = f.read()
    bits = extract_bits(text)

    for offset in range(0, max(0, len(bits) - 32) + 1):
        if bits_to_int(bits[offset:offset + 16]) != MAGIC:
            continue
        length = bits_to_int(bits[offset + 16:offset + 32])
        if length <= 0 or length > 100000:
            continue
        start = offset + 32
        end = start + length * 8
        if end + 16 > len(bits):
            continue
        pb = bits[start:end]
        payload = bytes(bits_to_int(pb[i:i + 8]) for i in range(0, len(pb), 8))
        if crc16(payload) == bits_to_int(bits[end:end + 16]):
            sys.stdout.write(payload.decode('utf-8') + '\n')
            return
    print('no hidden message found', file=sys.stderr)
    sys.exit(1)


if __name__ == '__main__':
    main()
