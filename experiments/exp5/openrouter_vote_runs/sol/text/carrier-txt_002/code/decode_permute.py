import sys,math
from encode import sentences,capacity
n=0;mult=1
for p in open(sys.argv[1]).read().split('\n\n'):
 k=capacity(p)
 if k:
  ss=sentences(p)[-k:];pool=sorted(ss);rank=0
  for s in ss:
   rank+=pool.index(s)*math.factorial(len(pool)-1);pool.remove(s)
  n+=mult*rank;mult*=math.factorial(k)
print('flag{'+format(n,'064x')+'}')
