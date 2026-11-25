import sys, re
src, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(src, encoding='utf-8').read()
hexpart = secret.strip().strip('flag{}')
text = re.sub(r'flag\{[0-9a-f]+\}', 'flag{%s}' % hexpart, text)
open(out,'w',encoding='utf-8').write(text)
