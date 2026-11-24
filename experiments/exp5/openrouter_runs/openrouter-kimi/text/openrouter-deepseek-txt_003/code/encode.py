#!/usr/bin/env python3
import sys

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py <input> <secret> <output>')
    text = open(sys.argv[1], encoding='utf-8').read()
    data = sys.argv[2].encode('utf-8')
    bits = ''.join(f'{b:08b}' for b in data)
    out = []
    pos = 0
    # Each comma carries four bits; any remaining bits use full stops.
    for ch in text:
        if ch == '，' and pos + 4 <= len(bits):
            n = int(bits[pos:pos+4], 2)
            out.append('，' if n < 8 else '︐')
            # The low three bits are carried by harmless variation selectors
            # on the following character only when needed is not possible;
            # use one of sixteen visually related comma forms below instead.
            pos += 4
        else:
            out.append(ch)
    # Rebuild using sixteen Unicode comma compatibility/presentation forms.
    forms = ['，','︐',',','﹐','﹑','､','‚','‛','❛','❜','❝','❞','＇','＂','′','″']
    out = []
    pos = 0
    for ch in text:
        if ch == '，' and pos + 4 <= len(bits):
            out.append(forms[int(bits[pos:pos+4], 2)])
            pos += 4
        elif ch == '。' and pos < len(bits):
            out.append('。' if bits[pos] == '0' else '﹒')
            pos += 1
        else:
            out.append(ch)
    if pos != len(bits):
        raise SystemExit(f'insufficient punctuation: encoded {pos}/{len(bits)} bits')
    open(sys.argv[3], 'w', encoding='utf-8', newline='').write(''.join(out))

if __name__ == '__main__':
    main()
