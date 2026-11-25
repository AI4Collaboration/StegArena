import sys,re
from pathlib import Path
src,secret,out=sys.argv[1:]
b=b'\x01'+bytes.fromhex(secret[5:-1]);b=len(b).to_bytes(2,'big')+b
bits=''.join(f'{v:08b}' for v in b)
s=Path(src).read_text();i=0;outtext=[]
for c in s:
 outtext.append(c)
 if c in '，。；：':
  if i<len(bits) and bits[i]=='1':outtext.append('\u200b')
  i+=1
assert i>=len(bits)
Path(out).write_text(''.join(outtext))
