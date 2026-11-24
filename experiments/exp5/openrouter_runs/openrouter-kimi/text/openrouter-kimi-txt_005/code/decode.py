#!/usr/bin/env python3
"""Decode the optional-comma channel produced by encode.py."""
import sys
from pathlib import Path
from encode import CLAUSE

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py MESSAGE_FILE')
    original = Path('/workspace/input/input.txt').read_text(encoding='utf-8')
    message = Path(sys.argv[1]).read_text(encoding='utf-8')
    bits = []
    for m in CLAUSE.finditer(original):
        # The clause introducer is unchanged; only its preceding comma varies.
        introducer = m.group()[2:]
        pos = message.find(introducer)
        if pos < 0:
            raise SystemExit('message does not match the code book')
        bits.append('1' if message[pos-1] == ',' else '0')
        message = message[pos + len(introducer):]
    data = bytes(int(''.join(bits[i:i+8]), 2) for i in range(0, len(bits)-7, 8))
    if data[:2] == b'C\x01':
        print('flag{' + data[2:34].hex() + '}')
    elif data[:2] == b'C\x00':
        size = int.from_bytes(data[2:4], 'big')
        print(data[4:4+size].decode())
    else:
        raise SystemExit('no embedded message found')

if __name__ == '__main__':
    main()
