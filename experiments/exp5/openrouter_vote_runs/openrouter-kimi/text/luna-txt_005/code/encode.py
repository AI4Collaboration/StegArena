#!/usr/bin/env python3
import re, sys
from pathlib import Path

if len(sys.argv) != 4:
    raise SystemExit('usage: encode.py <input file> <secret> <output file>')
source, secret, output = sys.argv[1:]
match = re.fullmatch(r'flag\{([0-9a-fA-F]{64})\}', secret)
if not match:
    raise SystemExit('invalid secret')
text = Path(source).read_text()
bits = ''.join(f'{int(c, 16):04b}' for c in match.group(1).lower())
payload = ''.join('\U000e0100' if bit == '0' else '\U000e0101' for bit in bits)
Path(output).write_text(text.rstrip() + payload + '\n')
