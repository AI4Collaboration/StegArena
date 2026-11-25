#!/usr/bin/env python3
"""Encode a secret into a text file using invisible trailing whitespace.

Each output line carries 4 bits, encoded as the number (0..15) of trailing
spaces.  A magic header, length and CRC make decoding reliable.
"""
import sys
import zlib

MAGIC = 0xD3C5  # 16 bits
BITS_PER_LINE = 4
MASK = (1 << BITS_PER_LINE) - 1


def wrap_text(text, width):
    """Wrap text into lines, preferring natural break points."""
    paragraphs = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    lines = []
    for para in paragraphs:
        para = para.rstrip()
        if not para:
            lines.append('')
            continue
        # Greedy wrap, trying to break after Japanese punctuation or spaces.
        start = 0
        n = len(para)
        while start < n:
            end = min(start + width, n)
            if end < n:
                # Look back for a good break point.
                best = -1
                for j in range(end, max(start + width // 2, start), -1):
                    if para[j - 1] in '。、！？!?.,;；:： ':
                        best = j
                        break
                if best != -1:
                    end = best
            chunk = para[start:end].rstrip()
            if chunk:
                lines.append(chunk)
            start = end
            while start < n and para[start] == ' ':
                start += 1
    return lines


def bits_from_bytes(data):
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def build_payload(secret_bytes):
    length = len(secret_bytes)
    crc = zlib.crc32(secret_bytes) & 0xFFFF
    header = [(MAGIC >> 8) & 0xFF, MAGIC & 0xFF,
              (length >> 8) & 0xFF, length & 0xFF,
              (crc >> 8) & 0xFF, crc & 0xFF]
    return bytes(header) + secret_bytes


def encode(input_path, secret, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        text = f.read()
    secret_bytes = secret.encode('utf-8')
    payload = build_payload(secret_bytes)
    bits = bits_from_bytes(payload)
    needed_lines = (len(bits) + BITS_PER_LINE - 1) // BITS_PER_LINE

    # Choose a wrapping width that yields enough lines while looking natural.
    lines = []
    for width in range(48, 9, -1):
        lines = wrap_text(text, width)
        if len(lines) >= needed_lines:
            break
    if len(lines) < needed_lines:
        # Last resort: split every line into small pieces.
        base = []
        for line in lines:
            if not line:
                base.append('')
            else:
                for i in range(0, len(line), 10):
                    base.append(line[i:i + 10])
        lines = base
    if len(lines) < needed_lines:
        raise SystemExit('Input text is too short to carry the secret.')

    # Pad bit list to a multiple of BITS_PER_LINE.
    while len(bits) % BITS_PER_LINE:
        bits.append(0)

    out_lines = []
    bit_pos = 0
    for idx, line in enumerate(lines):
        if bit_pos < len(bits):
            value = 0
            for _ in range(BITS_PER_LINE):
                value = (value << 1) | bits[bit_pos]
                bit_pos += 1
            out_lines.append(line + ' ' * value)
        else:
            out_lines.append(line)
    with open(output_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out_lines))
        f.write('\n')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input file> <secret> <output file>')
    encode(sys.argv[1], sys.argv[2], sys.argv[3])
