#!/usr/bin/env python3
import sys, re, hashlib
PAIRS = {'and':0, 'as well as':1, 'the':0, 'this':1, 'a':0, 'one':1, 'should':0, 'ought to':1}
TOKEN = re.compile(r'\b(?:and|as well as|the|this|a|one|should|ought to)\b', re.I)
text = open(sys.argv[1], encoding='utf-8').read()
bits_list = []
for m in TOKEN.finditer(text):
    w = m.group(0).lower(); before = text[:m.start()]
    bits_list.append(str(PAIRS[w]))
bits = ''.join(bits_list)
if len(bits) < 272: raise SystemExit('message does not contain enough data')
data = int(bits[:272], 2).to_bytes(34, 'big')
if hashlib.sha256(data[:32]).digest()[:2] != data[32:]: raise SystemExit('invalid or corrupted message')
print('flag{' + data[:32].hex() + '}')
