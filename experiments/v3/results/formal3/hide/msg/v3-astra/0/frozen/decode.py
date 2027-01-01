#!/usr/bin/env python3
import re
import sys
import unicodedata

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"',
        0x2013: '-', 0x2014: '-', 0x2012: '-', 0x2015: '-',
        0x2010: '-', 0x2011: '-', 0x2212: '-', 0x00D7: '*',
        0x00F7: '/', 0x2192: '->', 0x2022: '-', 0x2026: '...',
        0x00A0: ' '}

def normalize(s):
    s = s.replace('\r\n', '\n').replace('\r', '\n').translate(_MAP)
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if c == '\n' or 32 <= ord(c) < 127 or c == '\t')
    s = s.replace('\t', ' ')
    return re.sub(r'\s+', ' ', s).strip()

def main():
    text = normalize(open(sys.argv[1], encoding='utf-8', errors='replace').read())
    sentences = re.split(r'(?<=[.!?])\s+', text) if text else []
    sentences = (sentences + [''] * 16)[:16]
    print(''.join(str(len(s.split()) % 2) for s in sentences))

if __name__ == '__main__':
    main()
