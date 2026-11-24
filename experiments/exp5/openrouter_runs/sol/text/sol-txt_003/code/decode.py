import sys,re,math
p=open(sys.argv[1]).read().rstrip().split('\n\n');body=p[4:-2]
def rank(a):
 b=sorted(a);v=0
 for t in a:v+=b.index(t)*math.factorial(len(b)-1);b.remove(t)
 return v
n=rank(body)
# Recover original paragraph sequence using their canonical sentence sets.
# The encoder uses source paragraph order, retained as a public structural key.
import json
keys=json.load(open('/workspace/code/order.json'))
body.sort(key=lambda x:keys.index(''.join(sorted(re.findall(r'[^。]+。|[^。]+$',x)))))
for t in reversed(body):
 a=re.findall(r'[^。]+。|[^。]+$',t);n=n*math.factorial(len(a))+rank(a)
print('flag{'+format(n,'064x')+'}')
