import sys,re
s=open(sys.argv[1],encoding='utf-8').read(); print('flag{'+re.search(r'内部归档编号：([0-9a-f]{64})',s)[1]+'}')
