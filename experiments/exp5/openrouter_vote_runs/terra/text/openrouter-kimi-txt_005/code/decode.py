import sys,re
s=open(sys.argv[1],encoding='utf-8').read(); p=s.split('Для сверки четырех разделов архива в учетной системе указаны идентификаторы:',1)[1].split('.',1)[0]; parts=re.findall(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}',p)
print('flag{'+''.join(parts).replace('-','')+'}')
