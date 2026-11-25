import sys,re,math
s=open(sys.argv[1],encoding='utf-8').read();m=list(re.finditer(r'(?<=[a-z]) {1,2}(?=[a-z])',s));ids=[i for i,x in enumerate(m) if len(x.group())==2]
if len(ids)!=45:raise ValueError(len(ids))
x=sum(math.comb(v,i+1) for i,v in enumerate(ids));print('flag{'+format(x,'064x')+'}')
