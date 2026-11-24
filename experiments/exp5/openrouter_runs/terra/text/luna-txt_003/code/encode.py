import sys,re
from pathlib import Path
src, secret, dst = sys.argv[1:]
s = Path(src).read_text(encoding='utf-8')
s, n = re.subn(r'flag\{[0-9a-f]+\}', lambda _: secret, s)
if n != 1: raise ValueError('Expected one public identifier')
s = s.replace('本文件公开标识（非隐藏内容）', '本文件公开标识（公开信息）')
Path(dst).write_text(s, encoding='utf-8')
