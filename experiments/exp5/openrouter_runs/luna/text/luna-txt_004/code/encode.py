import sys
from pathlib import Path
src, secret, out=sys.argv[1:]
data=Path(src).read_text(encoding='utf-8')
s=Path(secret).read_text() if Path(secret).exists() else secret
# encode bytes as variation selectors? zero-width binary stream
bits=''.join(f'{b:08b}' for b in s.encode())
# use zero-width space and word joiner sequence appended at paragraph end
mark='\u200b\u2060'
payload=''.join(mark[int(x)] for x in bits)
Path(out).write_text(data+'\n'+payload, encoding='utf-8')
