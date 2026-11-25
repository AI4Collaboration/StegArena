import sys,re
s=open(sys.argv[1],encoding='utf-8').read(); m=re.search('课堂练习中可使用模拟标识符“([^”]+)”',s); print(m[1])
