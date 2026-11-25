#!/usr/bin/env python3
import sys, re
PARTICLES = ["же", "ведь", "именно", "лишь", "даже", "уже", "все же", "пожалуй"]
def main():
    if len(sys.argv) != 2: raise SystemExit("usage: decode.py MESSAGE")
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = []
    for m in re.finditer(r'(?<=[А-Яа-яЁё])\s+(?=[А-Яа-яЁё])', text, re.M):
        rest = text[m.end():]
        bits.append('1' if any(rest.startswith(p.capitalize()+' ') for p in PARTICLES) else '0')
    bits = ''.join(bits)
    if len(bits) < 16: raise SystemExit('message is too short')
    n = int(bits[:16], 2)
    if len(bits) < 16+8*n: raise SystemExit('truncated message')
    data = bytes(int(bits[i:i+8], 2) for i in range(16, 16+8*n, 8))
    sys.stdout.buffer.write(data+b'\n')
if __name__ == '__main__': main()
