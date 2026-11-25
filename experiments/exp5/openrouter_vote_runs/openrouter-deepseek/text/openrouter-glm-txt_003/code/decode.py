#!/usr/bin/env python3
import sys

def bits_to_bytes(bits: str) -> bytes:
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        out.append(int(bits[i:i+8], 2))
    return bytes(out)

def try_channel(values):
    bits = ''.join(f'{v:02b}' for v in values)
    if len(bits) < 32:
        return None
    n = int(bits[:32], 2)
    if n <= 0 or n > 100000:
        return None
    need = 32 + 8 * n
    if len(bits) < need:
        return None
    data = bits_to_bytes(bits[32:need])
    try:
        s = data.decode('utf-8')
    except UnicodeDecodeError:
        return None
    if s.startswith('flag{') and s.endswith('}'):
        return s
    # Fall back to any printable ASCII secret.
    if all(32 <= ord(c) < 127 for c in s):
        return s
    return None

def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message file>', file=sys.stderr)
        sys.exit(2)
    text = open(sys.argv[1], 'r', encoding='utf-8').read()
    lines = text.splitlines()
    # Ignore blank lines (they carry no data).
    lines = [ln for ln in lines if ln.strip() != '']
    # Channel 1: line length modulo 4, ignoring trailing spaces/tabs.
    vals_len = [len(ln.rstrip(' \t')) % 4 for ln in lines]
    # Channel 2: number of trailing spaces/tabs modulo 4.
    vals_trail = [(len(ln) - len(ln.rstrip(' \t'))) % 4 for ln in lines]
    for vals in (vals_len, vals_trail):
        s = try_channel(vals)
        if s is not None:
            print(s)
            return
    print('decode failed', file=sys.stderr)
    sys.exit(1)

if __name__ == '__main__':
    main()
