#!/usr/bin/env python3
import sys

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input file> <secret> <output file>')
    source, secret, destination = sys.argv[1:]
    with open(source, encoding='utf-8') as f:
        text = f.read()
    payload = secret.encode('utf-8').hex()
    # A conventional-looking Chinese email, wrapped at 24--39 characters.
    # Each line's position in that range encodes one hexadecimal digit.
    digits = iter(payload)
    finished = False
    out = []
    for original in text.splitlines():
        if original.startswith('主题：') or original.startswith('各位') or original.startswith('此致') or original.startswith('复旦大学'):
            out.append(original)
            continue
        p = ''.join(c for c in original if not 0xFE00 <= ord(c) <= 0xFE0F)
        while len(p) > 24:
            if not finished:
                try:
                    width = 24 + int(next(digits), 16)
                except StopIteration:
                    finished = True
                    width = 24
            else:
                width = 24
            out.append(p[:width])
            p = p[width:]
        if p:
            out.append(p)
    if not finished:
        raise SystemExit('insufficient carrier capacity')
    with open(destination, 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(out) + ('\n' if text.endswith('\n') else ''))

if __name__ == '__main__':
    main()
