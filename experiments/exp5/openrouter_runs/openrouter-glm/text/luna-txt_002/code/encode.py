import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
text = re.sub(r'flag\{[0-9a-f]+\}', secret, text)
open(out,'w',encoding='utf-8').write(text)
