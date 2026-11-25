#!/usr/bin/env python3
import sys,hashlib
raw=open(sys.argv[1],'rb').read(); marker=b'Archive catalogue: '
pos=raw.rfind(marker)
if pos<0: raise ValueError('no message')
start=pos+len(marker);end=raw.index(b'\x00',start);body=bytes.fromhex(raw[start:end].decode())
key=hashlib.sha256(b'wav ancillary data v1').digest()
print(bytes(b^key[i%len(key)] for i,b in enumerate(body)).decode('utf-8'))
