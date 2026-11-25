import sys,re
s=open(sys.argv[1],encoding='utf8').read()
p=s.split('Для сверки учетных записей в рабочем перечне используются номера: ',1)[1].split('.',1)[0]
a=[int(v) for v in re.findall(r'\b\d{5}\b',p)]
assert len(a)==16
x=0
for v in reversed(a): x=x*100000+v
print('flag{'+format(x,'064x')+'}')
