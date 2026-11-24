import sys,re,math
v=0;mult=1
for p in open(sys.argv[1],encoding='utf8').read().strip().split('\n\n'):
 a=re.split(r'(?<=[.!?]) (?=[А-Я])',p);pool=sorted(a);rank=0
 for x in a:
  i=pool.index(x);rank+=i*math.factorial(len(pool)-1);pool.pop(i)
 v+=mult*rank;mult*=math.factorial(len(a))
print('flag{'+format(v,'064x')+'}')
