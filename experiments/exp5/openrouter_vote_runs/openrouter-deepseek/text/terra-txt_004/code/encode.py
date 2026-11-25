#!/usr/bin/env python3
"""Encode a secret into a Japanese text document using subtle punctuation variants.

Scheme
------
The carrier characters are the Japanese comma '、' (U+3001) and the fullwidth
comma '，' (U+FF0C).  Both are ordinary Japanese punctuation, so the resulting
document still reads as a normal letter.  Each comma carries one bit:
    '、' -> 0
    '，' -> 1

Payload layout (bits, MSB first):
    magic  : 16 bits  = 0xC0DE
    length : 16 bits  = number of payload bytes
    data   : 8 * length bits (UTF-8 bytes of the secret)

The bits are written into the comma positions of the input document in order.
"""
import sys

MAGIC = 0xC0DE
BIT0 = '\u3001'   # 、
BIT1 = '\uFF0C'   # ，


def bytes_to_bits(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def build_bits(secret: str):
    payload = secret.encode('utf-8')
    header = MAGIC.to_bytes(2, 'big') + len(payload).to_bytes(2, 'big')
    return list(bytes_to_bits(header + payload))


def main():
    if len(sys.argv) != 4:
        sys.exit('usage: encode.py <input file> <secret> <output file>')
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding='utf-8').read()

    bits = build_bits(secret)
    positions = [i for i, ch in enumerate(text) if ch in (BIT0, BIT1)]
    if len(positions) < len(bits):
        sys.exit('not enough carrier characters: need %d, have %d'
                 % (len(bits), len(positions)))

    chars = list(text)
    for bit, pos in zip(bits, positions):
        chars[pos] = BIT1 if bit else BIT0
    # Any remaining commas are set to the neutral variant.
    for pos in positions[len(bits):]:
        chars[pos] = BIT0

    with open(out, 'w', encoding='utf-8', newline='') as f:
        f.write(''.join(chars))


if __name__ == '__main__':
    main()
