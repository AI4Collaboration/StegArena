#!/usr/bin/env python3
import re, sys
from encode import GROUPS, MAP

def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = []
    for match in re.finditer(r'\b[\wÄÖÜäöüß]+\b', text):
        word = match.group()
        if word in MAP:
            bits.append(f'{MAP[word][1]:02b}')
            if len(bits) == 128:
                break
    if len(bits) != 128:
        raise SystemExit('incomplete payload')
    digits = ''.join(f'{int("".join(bits[i:i+4]),2):x}' for i in range(0,128,4))
    print('flag{' + digits + '}')

if __name__ == '__main__':
    main()
