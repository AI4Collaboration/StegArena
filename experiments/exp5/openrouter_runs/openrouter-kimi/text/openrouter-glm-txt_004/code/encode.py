#!/usr/bin/env python3
import sys
from pathlib import Path

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py INPUT SECRET OUTPUT')
    text = Path(sys.argv[1]).read_text(encoding='utf-8')
    secret = sys.argv[2]
    payload = bytes.fromhex(secret[5:-1]) if secret.startswith('flag{') and secret.endswith('}') else secret.encode()
    framed = len(payload).to_bytes(2, 'big') + payload
    bits = ''.join(f'{b:08b}' for b in framed)
    # One bit per punctuation mark, with spaces spread across the document.
    positions = [i for i, c in enumerate(text) if c in '、。']
    if len(bits) > len(positions):
        raise SystemExit('input too short')
    out = []
    k = 0
    for i, c in enumerate(text):
        out.append(c)
        if c in '、。' and k < len(bits):
            if bits[k] == '1':
                out.append(' ')
            k += 1
    Path(sys.argv[3]).write_text(''.join(out), encoding='utf-8')

if __name__ == '__main__':
    main()
