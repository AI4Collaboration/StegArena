#!/usr/bin/env python3
import sys
from encode import PAIRS

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py <message>')
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = []
    occupied = []
    for original, replacement in PAIRS:
        start = 0
        while True:
            a = text.find(original, start)
            b = text.find(replacement, start)
            if a < 0 and b < 0:
                break
            if b < 0 or (a >= 0 and a < b):
                at, token, bit = a, original, 0
            else:
                at, token, bit = b, replacement, 1
            if any(x <= at < y for x, y in occupied):
                start = at + len(token)
                continue
            bits.append(bit)
            occupied.append((at, at + len(token)))
            start = at + len(token)
    raw = bytes(sum(bits[i+j] << (7-j) for j in range(8))
                for i in range(0, len(bits)-7, 8))
    if len(raw) < 4:
        raise SystemExit('no payload')
    size = int.from_bytes(raw[:4], 'big')
    if size > len(raw)-4:
        raise SystemExit('truncated payload')
    sys.stdout.write(raw[4:4+size].decode('utf-8'))

if __name__ == '__main__':
    main()
