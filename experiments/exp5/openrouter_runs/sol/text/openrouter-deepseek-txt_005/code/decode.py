import sys,re
from pathlib import Path
bits=''
for line in Path(sys.argv[1]).read_text().splitlines():
 gaps=[len(x) for x in re.findall(' +',line)]
 if gaps and min(gaps)!=max(gaps):bits+=str(int(gaps[0]<gaps[-1]))
 if len(bits)>=256:break
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
