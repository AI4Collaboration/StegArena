#!/usr/bin/env python3
import sys
from encode import slots
text=open(sys.argv[1],encoding='utf-8').read();bits=''
for start,end,a,b in slots(text):bits+='1' if text[start:end].lower()==b else '0'
length=int(bits[:16],2);data=bytes(int(bits[i:i+8],2) for i in range(16,16+length*8,8));sys.stdout.write(data.decode())
