#!/usr/bin/env python3
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit('usage: decode.py <message file>')
text = Path(sys.argv[1]).read_text()
bits = ''.join('0' if c == '\U000e0100' else '1' for c in text if c in '\U000e0100\U000e0101')[-256:]
if len(bits) != 256:
    raise SystemExit('no embedded message found')
print('flag{' + ''.join(f'{int(bits[i:i+4], 2):x}' for i in range(0, 256, 4)) + '}')
