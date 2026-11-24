#!/usr/bin/env python3
import sys
from pathlib import Path

def main():
    text = Path(sys.argv[1]).read_text(encoding='utf-8')
    bits = ''
    for i, c in enumerate(text):
        if c in '、。':
            bits += '1' if i + 1 < len(text) and text[i + 1] == ' ' else '0'
    if len(bits) < 16:
        raise SystemExit('no framed payload')
    n = int(bits[:16], 2)
    end = 16 + n * 8
    if len(bits) < end:
        raise SystemExit('truncated payload')
    data = bytes(int(bits[i:i+8], 2) for i in range(16, end, 8))
    if n == 32:
        data = ('flag{' + data.hex() + '}').encode()
    sys.stdout.buffer.write(data + b'\n')

if __name__ == '__main__':
    main()
