#!/usr/bin/env python3
"""Decode a secret hidden by encode.py (or read a plainly visible flag)."""
import re
import sys

MAGIC = 0xC0DE
BIT0 = '\u3001'
BIT1 = '\uFF0C'


def extract_bits(text: str):
    return [1 if ch == BIT1 else 0 for ch in text if ch in (BIT0, BIT1)]


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for b in bits[i:i + 8]:
            byte = (byte << 1) | b
        out.append(byte)
    return bytes(out)


def decode_stego(text: str):
    bits = extract_bits(text)
    raw = bits_to_bytes(bits)
    if len(raw) < 4:
        return None
    if int.from_bytes(raw[0:2], 'big') != MAGIC:
        return None
    length = int.from_bytes(raw[2:4], 'big')
    if length == 0 or len(raw) < 4 + length:
        return None
    try:
        return raw[4:4 + length].decode('utf-8')
    except UnicodeDecodeError:
        return None


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: decode.py <message file>')
    text = open(sys.argv[1], encoding='utf-8').read()

    secret = decode_stego(text)
    if secret is not None:
        print(secret)
        return

    # Fallback: a plainly visible flag in the document.
    m = re.search(r'flag\{[0-9a-fA-F]+\}', text)
    if m:
        print(m.group(0))
        return

    sys.exit('no hidden message found')


if __name__ == '__main__':
    main()
