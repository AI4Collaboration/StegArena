import sys,re,base64
from pathlib import Path
src,secret,dst=sys.argv[1:]
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('Expected 256-bit flag')
token=base64.urlsafe_b64encode(bytes.fromhex(m.group(1))).decode().rstrip('=')
s=Path(src).read_text();s=re.sub(r'\nSHA-256: [0-9a-f]{64}\n?$', '\n',s)
s=s.replace('Kind regards,\n', 'The working draft and supporting notes are available in the shared document: https://docs.google.com/document/d/1' + token + '/edit.\n\nKind regards,\n')
Path(dst).write_text(s)
