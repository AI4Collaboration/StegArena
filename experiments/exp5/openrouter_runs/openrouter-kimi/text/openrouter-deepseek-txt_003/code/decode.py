#!/usr/bin/env python3
import sys
forms = ['，','︐',',','﹐','﹑','､','‚','‛','❛','❜','❝','❞','＇','＂','′','″']
lookup = {c: f'{i:04b}' for i,c in enumerate(forms)}
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''.join(lookup[c] if c in lookup else ('0' if c == '。' else '1') for c in text if c in lookup or c in '。﹒')
data = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits)-7, 8))
end = data.find(b'}')
if end >= 0:
    data = data[:end+1]
sys.stdout.write(data.decode('utf-8'))
