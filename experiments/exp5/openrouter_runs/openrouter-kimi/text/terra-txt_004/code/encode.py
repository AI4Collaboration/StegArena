#!/usr/bin/env python3
import sys

# Two payload bits are carried by the customary width/form of ordinary
# Japanese punctuation.  The wording and line structure remain untouched.
PAIRS = {
    '、': ('、', '﹐', '，', ','),   # U+3001, U+FE51, U+FF0C, U+002C
    '。': ('。', '﹒', '．', '.'),   # U+3002, U+FE52, U+FF0E, U+002E
}

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py INPUT SECRET OUTPUT')
    text = open(sys.argv[1], encoding='utf-8').read()
    # Remove the sample document's flag-shaped placeholder reference.
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith('管理番号：'):
            ending = '\n' if line.endswith('\n') else ''
            lines[i] = '管理番号：ISC-2024-1022' + ending
    text = ''.join(lines)
    data = sys.argv[2].encode('utf-8')
    bits = ''.join(f'{b:08b}' for b in len(data).to_bytes(2, 'big') + data)
    slots = [i for i, c in enumerate(text) if c in PAIRS]
    if (len(bits) + 1) // 2 > len(slots):
        raise SystemExit('not enough punctuation in cover text')
    out = list(text)
    for n, i in enumerate(slots):
        chunk = bits[2*n:2*n+2].ljust(2, '0')
        out[i] = PAIRS[text[i]][int(chunk, 2)]
    open(sys.argv[3], 'w', encoding='utf-8', newline='').write(''.join(out))

if __name__ == '__main__':
    main()
