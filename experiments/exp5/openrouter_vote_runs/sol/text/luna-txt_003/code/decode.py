import sys,re
print(re.findall(r'flag\{[0-9a-f]+\}',open(sys.argv[1]).read())[-1])
