import re,sys
from pathlib import Path
b=''.join('1' if x==b'\r\n' else '0' for x in re.findall(b'\r?\n',Path(sys.argv[1]).read_bytes()))[:256]
print('flag{'+''.join(format(int(b[i:i+4],2),'x') for i in range(0,256,4))+'}')
