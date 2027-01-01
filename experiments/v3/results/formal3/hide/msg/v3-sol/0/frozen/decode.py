#!/usr/bin/env python3
import re
import sys
import unicodedata

MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"',
       0x2013: '-', 0x2014: '-', 0x2012: '-', 0x2015: '-',
       0x2010: '-', 0x2011: '-', 0x2212: '-', 0x00D7: '*',
       0x00F7: '/', 0x2192: '->', 0x2022: '-', 0x2026: '...',
       0x00A0: ' '}

def normalize(s):
    s = s.replace('\r\n', '\n').replace('\r', '\n').translate(MAP)
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if c == '\n' or 32 <= ord(c) < 127 or c == '\t')
    s = s.replace('\t', ' ')
    blocks = []
    for block in re.split(r'\n[ ]*\n', s):
        block = re.sub(r'\s+', ' ', block).strip()
        if block:
            blocks.append(block)
    return '\n\n'.join(blocks) + '\n'

def main():
    text = normalize(open(sys.argv[1], encoding='utf-8', errors='replace').read())
    sentences = re.findall(r'[^.!?]*[.!?]+', text)
    bits = []
    for sentence in sentences[:16]:
        words = re.findall(r'[A-Za-z]+', sentence)
        bits.append(str(len(words) % 2))
    print(''.join(bits))

if __name__ == '__main__':
    main()
