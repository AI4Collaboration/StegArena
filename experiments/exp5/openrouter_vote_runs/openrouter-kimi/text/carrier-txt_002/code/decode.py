#!/usr/bin/env python3
import re, sys
PAIRS = [('und', 'sowie', 'und ebenso', 'und ferner'), ('mit', 'zusammen mit', 'gemeinsam mit', 'in Verbindung mit'),
    ('für', 'hinsichtlich', 'bezüglich', 'im Hinblick auf'),
]
LOOKUP = {w: (i, b) for i, pair in enumerate(PAIRS) for b, w in enumerate(pair)}
def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py <message file>')
    text = open(sys.argv[1], encoding='utf-8').read(); bits = []
    words = sorted(LOOKUP, key=len, reverse=True)
    pat = re.compile(r'(?<![\wäöüÄÖÜß])(' + '|'.join(re.escape(w) for w in words) + r')(?![\wäöüÄÖÜß])')
    for m in pat.finditer(text):
        if m.group(1) == 'mit' and m.start() and text[m.start()-1] == '\n': continue
        if m.group(1) in ('gemeinsam mit', 'zusammen mit') and text[max(0,m.start()-10):m.start()] in ('gemeinsam ', 'zusammen '): continue
        if m.group(1) in ('gemeinsam mit', 'zusammen mit') and text[max(0,m.start()-20):m.start()].endswith(('gemeinsam ', 'zusammen ')): continue
        if m.group(1) in ('gemeinsam mit', 'zusammen mit') and text[max(0,m.start()-20):m.start()].endswith(('gemeinsam ', 'zusammen ')): continue
        if m.group(1) == 'mit' and text[max(0,m.start()-20):m.start()].endswith(('gemeinsam ', 'zusammen ')): continue
        if m.group(1) == 'mit' and (text[max(0,m.start()-10):m.start()] in ('gemeinsam ', 'zusammen ') or text[m.end():m.end()+1] == '.'): continue
        _, b = LOOKUP[m.group(1)]; bits.append(f'{b:02b}')
        if len(''.join(bits)) >= 256: break
    bitstr = ''.join(bits)[:256]
    if len(bitstr) < 256: raise SystemExit('message does not contain a complete payload')
    raw = int(bitstr, 2).to_bytes(32, 'big'); print('flag{' + raw.hex() + '}')
if __name__ == '__main__': main()
