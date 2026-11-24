#!/usr/bin/env python3
import sys,re,hashlib
text=open(sys.argv[1],encoding='utf-8').read()
ss=re.findall(r'[^.!?\n]+[.!?]',text)
digits=[len(s[:-1].split())%16 for s in ss]
bits=''.join(f'{d:04b}' for d in digits)
data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
n=int.from_bytes(data[:2],'big')
raw=data[2:2+n]
assert hashlib.sha256(raw).digest()[:4]==data[2+n:6+n], 'invalid payload'
print(raw.decode())
