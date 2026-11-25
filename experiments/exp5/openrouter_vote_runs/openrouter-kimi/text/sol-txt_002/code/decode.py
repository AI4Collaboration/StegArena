#!/usr/bin/env python3
import sys,zlib
text=open(sys.argv[1],encoding='utf-8',newline='').read()
bits=''.join('1' if c=='\u2060' else '0' for c in text if c in '\u2060\ufeff')
n=len(bits)//8
raw=int(bits,2).to_bytes(n,'big')
print(zlib.decompress(raw).decode())
