import sys,re
from pathlib import Path
s=Path(sys.argv[1]).read_text()
rows=re.findall(r'｜(\d+)｜(\d+)',s)
import random
rng=random.Random(20251030)
print('flag{'+''.join(f'{(int(v)//10-rng.randrange(20,180)*100)//7:02x}' for row in rows for v in row)+'}')
