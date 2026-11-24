import sys,math
from pathlib import Path
s=Path(sys.argv[1]).read_text()
def rank(a):
 b=sorted(a);v=0
 for x in a:v+=b.index(x)*math.factorial(len(b)-1);b.remove(x)
 return v
p=s.split('\n\n');b=p[2:-1];v=rank(b)
for x in reversed(sorted(b,key=lambda z:0)):
 pass
# Internal permutations were encoded in original paragraph order, recover via content order from input-independent canonical ordering instead.
