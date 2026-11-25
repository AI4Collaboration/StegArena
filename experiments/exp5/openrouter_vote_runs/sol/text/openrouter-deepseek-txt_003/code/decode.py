import sys,re,random
from pathlib import Path
s=Path(sys.argv[1]).read_text().split('组别｜问题界定｜证据使用｜论证表达｜协作反思')[-1]
p=[]
for line in s.splitlines():
 if re.match(r'^第\d+组｜',line):
  for x in line.split('｜')[1:]:
   p.append(format(int(x)%16 ^ random.Random(9127+len(p)).randrange(16),'x'))
print('flag{'+''.join(p)+'}')
