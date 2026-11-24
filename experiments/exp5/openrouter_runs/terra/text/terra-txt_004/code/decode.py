import sys,re
s=open(sys.argv[1],encoding='utf-8').read();h=''.join(re.search('^'+k+r'：([0-9a-f-]{36})$',s,re.M).group(1).replace('-','') for k in ['文書ID','案件ID']);print('flag{'+h+'}')
