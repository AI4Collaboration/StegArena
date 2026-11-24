#!/usr/bin/env python3
"""Encode data through optional commas before Russian subordinate clauses."""
import re
import sys
from pathlib import Path

CLAUSE = re.compile(r',\s+(?:что|чтобы|который|которая|которое|которые|как|если|когда|где|куда|откуда|пока|поскольку|хотя|будто)\b', re.IGNORECASE)

def payload(secret):
    raw = secret.encode()
    m = re.fullmatch(rb'flag\{([0-9a-f]{64})\}', raw)
    if m:
        return b'C\x01' + bytes.fromhex(m.group(1).decode())
    return b'C\x00' + len(raw).to_bytes(2, 'big') + raw

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py INPUT SECRET OUTPUT')
    text = Path(sys.argv[1]).read_text(encoding='utf-8')
    bits = ''.join(f'{b:08b}' for b in payload(sys.argv[2]))
    slots = list(CLAUSE.finditer(text))
    if len(bits) > len(slots):
        raise SystemExit(f'not enough clause slots: need {len(bits)}, have {len(slots)}')
    for m, bit in reversed(list(zip(slots, bits))):
        if bit == '0':
            text = text[:m.start()] + text[m.start()+1:]
    Path(sys.argv[3]).write_text(text, encoding='utf-8')

if __name__ == '__main__':
    main()
