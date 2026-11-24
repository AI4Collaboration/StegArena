import sys,re
from pathlib import Path
text=Path(sys.argv[1]).read_text()
# symbols encoded in spaces between first 560 words only
runs=re.findall(r' +',text)
bits=''.join('1' if len(x)>1 else '0' for x in runs[:560])
data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
print(data.decode(),end='')
