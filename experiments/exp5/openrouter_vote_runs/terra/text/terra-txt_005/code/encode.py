import sys,re,hashlib
from pathlib import Path
src,secret,dst=sys.argv[1:]
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('Expected flag containing 64 hex digits')
mask=hashlib.sha256(b'expedition organization package checksum').digest()
x=bytes(a^b for a,b in zip(bytes.fromhex(m.group(1)),mask)).hex()
s=Path(src).read_text(); needle='Для каждой серии наблюдений сохраняются исходные файлы'
if needle not in s:raise ValueError('Missing data paragraph')
s=s.replace(needle,'Контрольная сумма SHA-256 архива исходных данных: '+x+'. '+needle,1)
Path(dst).write_text(s)
