import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(); secret=sys.argv[2].encode()
# Compact hexadecimal identifiers without discarding their textual envelope.
import re
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',sys.argv[2])
payload=(b'\x01'+bytes.fromhex(m[1])) if m else b'\x00'+secret
bits=''.join(f'{b:08b}' for b in len(payload).to_bytes(2,'big')+payload)
bits+= '0'*((-len(bits))%3)
words=s.split(); out=[]; pos=0
for i in range(0,len(bits),3):
 n=8+int(bits[i:i+3],2); out.append(' '.join(words[pos:pos+n])); pos+=n
assert pos<=len(words)
# Continue with ordinary prose wrapping.
import textwrap
out.extend(textwrap.wrap(' '.join(words[pos:]),width=94))
Path(sys.argv[3]).write_text('\n'.join(out)+'\n')
