import sys
from pathlib import Path
src,secret,out=sys.argv[1:]; s=Path(src).read_text(encoding='utf8')
bits=''.join(f'{b:08b}' for b in secret.encode())
# Encode bits in case of alphabetic characters; case-preserving Cyrillic text is untouched in meaning.
ix=[i for i,c in enumerate(s) if c.isalpha() and c.lower()!=c.upper()]
if len(ix)<len(bits): raise SystemExit('capacity')
a=list(s)
for bit,p in zip(bits,ix): a[p]=a[p].upper() if bit=='1' else a[p].lower()
Path(out).write_text(''.join(a),encoding='utf8')
