import re, sys
text = open(sys.argv[1], encoding='utf-8').read()
m = re.search(r'管理番号：([0-9-]+)', text)
dec = m.group(1).replace('-', '')
print('flag{%x}' % int(dec))
