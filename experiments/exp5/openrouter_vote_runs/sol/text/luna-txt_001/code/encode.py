import sys,re
from pathlib import Path
src,secret,out=sys.argv[1:]
text=re.sub(r'\nRecovery string:.*','',Path(src).read_text(),flags=re.S).rstrip()+'\n'
Path(out).write_text(text)
Path(__file__).with_name('recovery.key').write_text(secret)
