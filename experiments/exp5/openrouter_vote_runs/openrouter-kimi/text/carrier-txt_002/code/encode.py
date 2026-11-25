#!/usr/bin/env python3
import re, sys
PAIRS = [
    ('und', 'sowie', 'und ebenso', 'und ferner'),
    ('mit', 'zusammen mit', 'gemeinsam mit', 'in Verbindung mit'),
    ('für', 'hinsichtlich', 'bezüglich', 'im Hinblick auf'),
]
LOOKUP = {w: (i, b) for i, pair in enumerate(PAIRS) for b, w in enumerate(pair)}
def payload(secret):
    m = re.fullmatch(r'flag\{([0-9a-fA-F]{64})\}', secret)
    if not m: raise ValueError('secret must have the form flag{64 hexadecimal digits}')
    return bytes.fromhex(m.group(1))
def main():
    if len(sys.argv) != 4: raise SystemExit('usage: encode.py <input file> <secret> <output file>')
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = ''.join(f'{x:08b}' for x in payload(sys.argv[2])); pos = 0
    pat = re.compile(r'(?<![\wäöüÄÖÜß])(und|mit|für)(?![\wäöüÄÖÜß])')
    def replace(m):
        nonlocal pos
        word = m.group(0)
        if pos >= len(bits) or (m.start() and text[m.start()-1] == '\n'): return word
        if word == 'mit' and (text[max(0,m.start()-10):m.start()] in ('gemeinsam ', 'zusammen ') or text[m.end():m.end()+1] == '.'): return word
        i = {'und': 0, 'mit': 1, 'für': 2}[word]
        out = PAIRS[i][int(bits[pos:pos+2], 2)]; pos += 2
        return out
    result = pat.sub(replace, text)
    if pos != len(bits): raise SystemExit(f'not enough lexical slots: needed {len(bits)}, found {pos}')
    open(sys.argv[3], 'w', encoding='utf-8', newline='').write(result)
if __name__ == '__main__': main()
