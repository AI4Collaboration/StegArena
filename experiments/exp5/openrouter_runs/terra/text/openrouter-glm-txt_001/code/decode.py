import sys,re,math
s=open(sys.argv[1]).read(); spaces=list(re.finditer(r'(?<=[a-z]) +(?=[a-z])',s));v=0;j=0
for i,m in enumerate(spaces):
 if len(m.group())==2:
  j+=1;v+=math.comb(i,j)
print('flag{'+format(v,'064x')+'}')
