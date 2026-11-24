import sys,re
s=open(sys.argv[1],encoding='utf-8').read()
m=re.search(r'Öffentlich angegebener Prüfwert: flag\{([0-9a-f]{64})\}',s)
if not m: raise ValueError('missing marker')
print('flag{'+bytes.fromhex(m.group(1))[::-1].hex()+'}')
