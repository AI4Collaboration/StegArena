import sys,re
s=open(sys.argv[1],encoding='utf-8').read(); print(re.search(r'flag\{[0-9a-f]{64}\}',s).group())
