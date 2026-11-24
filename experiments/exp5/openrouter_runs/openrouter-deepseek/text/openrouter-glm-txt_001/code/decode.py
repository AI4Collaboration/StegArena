#!/usr/bin/env python3
import re
import sys

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        text = f.read()
    bits = []
    for line in text.split('\n'):
        matches = list(re.finditer(r'\S+', line))
        for a, b in zip(matches, matches[1:]):
            gap = line[a.end():b.start()]
            bits.append('1' if len(gap) >= 2 else '0')
    if len(bits) < 16:
        print("no hidden data", file=sys.stderr)
        sys.exit(1)
    n = int(''.join(bits[:16]), 2)
    need = 16 + n * 8
    if len(bits) < need:
        print("truncated hidden data", file=sys.stderr)
        sys.exit(1)
    data = bytearray()
    for i in range(n):
        chunk = ''.join(bits[16 + i*8:16 + (i+1)*8])
        data.append(int(chunk, 2))
    sys.stdout.write(data.decode('utf-8'))

if __name__ == '__main__':
    main()
