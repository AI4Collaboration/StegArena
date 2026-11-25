import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(); secret=sys.argv[2].encode()
# Compact hexadecimal identifiers without discarding their textual envelope.
import re
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',sys.argv[2])
payload=(b'\x01'+bytes.fromhex(m[1])) if m else b'\x00'+secret
bits=''.join(f'{b:08b}' for b in len(payload).to_bytes(2,'big')+payload)
out=[]; k=0
for para in s.split('\n'):
 words=para.split(); pos=0
 while pos<len(words):
  n=1
  while pos+n<len(words) and len(' '.join(words[pos:pos+n+1]))<=78: n+=1
  if k<len(bits) and pos+n<len(words) and len(para)>500:
   if n%2!=int(bits[k]): n-=1
   k+=1
  out.append(' '.join(words[pos:pos+n])); pos+=n
 if not words: out.append('')
assert k==len(bits)
Path(sys.argv[3]).write_text('\n'.join(out)+'\n')
