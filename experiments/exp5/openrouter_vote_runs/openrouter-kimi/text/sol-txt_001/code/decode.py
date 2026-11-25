#!/usr/bin/env python3
import sys,re
from encode import channel
text=open(sys.argv[1]).read();d=channel();r={b:a for a,b in d.items()};bits=[]
for m in re.finditer('[A-Za-z]+',text):
 w=m.group().lower()
 if w in d:bits.append(0)
 elif w in r:bits.append(1)
 else:continue
 if len(bits)==256:break
if len(bits)<256:raise SystemExit('incomplete message')
raw=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,256,8))
print('flag{'+raw.hex()+'}')
