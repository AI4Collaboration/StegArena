import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
m = re.search(r'flag\{([0-9a-f]+)\}', text)
print('flag{%s}' % m.group(1))
