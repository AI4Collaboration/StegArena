#!/usr/bin/env python3
import sys

VALUES = {}
for group in (('、', '﹐', '，', ','), ('。', '﹒', '．', '.')):
    for value, char in enumerate(group):
        VALUES[char] = value

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py MESSAGE')
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = ''.join(f'{VALUES[c]:02b}' for c in text if c in VALUES)
    raw = int(bits[:16], 2)
    size = int.from_bytes(raw.to_bytes(2, 'big'), 'big')
    end = 16 + size * 8
    data = bytes(int(bits[i:i+8], 2) for i in range(16, end, 8))
    sys.stdout.write(data.decode('utf-8') + '\n')

if __name__ == '__main__':
    main()
