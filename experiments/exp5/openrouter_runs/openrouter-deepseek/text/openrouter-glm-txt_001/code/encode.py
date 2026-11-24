#!/usr/bin/env python3
import sys

def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(inp, 'r', encoding='utf-8') as f:
        text = f.read()
    sb = secret.encode('utf-8')
    bits = format(len(sb), '016b') + ''.join(format(b, '08b') for b in sb)
    pos = 0
    out_lines = []
    for line in text.split('\n'):
        toks = line.split()
        if not toks:
            out_lines.append('')
            continue
        parts = [toks[0]]
        for tok in toks[1:]:
            if pos < len(bits):
                sep = '  ' if bits[pos] == '1' else ' '
                pos += 1
            else:
                sep = ' '
            parts.append(sep)
            parts.append(tok)
        out_lines.append(''.join(parts))
    if pos < len(bits):
        print(f"not enough gaps: encoded {pos}/{len(bits)} bits", file=sys.stderr)
        sys.exit(1)
    with open(outp, 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(out_lines))

if __name__ == '__main__':
    main()
