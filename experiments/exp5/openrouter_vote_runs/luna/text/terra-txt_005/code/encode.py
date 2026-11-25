import sys
from pathlib import Path
text=Path(sys.argv[1]).read_text(encoding='utf-8')
bits=''.join(f'{b:08b}' for b in sys.argv[2].encode())
# Encode a bit in optional two spaces after punctuation; one space=0, two=1.
import re
matches=list(re.finditer(r'[.!?]',text))
if len(matches)<len(bits): raise ValueError('insufficient punctuation carriers')
out=[]; prev=0
for m,bit in zip(matches,bits):
    out.append(text[prev:m.end()]); out.append('  ' if bit=='1' else ' '); prev=m.end()
out.append(text[prev:])
Path(sys.argv[3]).write_text(''.join(out),encoding='utf-8')
