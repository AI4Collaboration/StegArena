#!/usr/bin/env python3
import re, sys
exec(open('/workspace/code/encode.py').read().split("if len(sys.argv) != 4:")[0])
REVERSE = {v:k for k,v in PAIRS.items()}
if len(sys.argv) != 2:
    raise SystemExit('usage: decode.py <message file>')
with open(sys.argv[1], encoding='utf-8', newline='') as f:
    text = f.read()
bits=[]
for m in re.finditer(r'[^\W\d_]+', text, re.UNICODE):
    w=m.group()
    if w in PAIRS: bits.append('0')
    elif w in REVERSE: bits.append('1')
if len(bits)<32: raise SystemExit('no embedded message')
length=int(''.join(bits[:32]),2);needed=32+length*8
if len(bits)<needed: raise SystemExit('truncated embedded message')
raw=bytes(int(''.join(bits[k:k+8]),2) for k in range(32,needed,8))
print(raw.decode())
