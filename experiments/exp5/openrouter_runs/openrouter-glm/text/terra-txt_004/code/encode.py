import re, sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
hexpart = secret.strip()
assert hexpart.startswith('flag{') and hexpart.endswith('}')
hexpart = hexpart[5:-1]
# 64 hex digits -> 32 decimal digits via int conversion
dec = str(int(hexpart, 16))
assert len(dec) <= 80
dec = dec.rjust(80, "0")
groups = '-'.join(dec[i:i+4] for i in range(0, 80, 4))
new, n = re.subn(r'管理番号：flag\{[^}]*\}', '管理番号：' + groups, text, count=1)
assert n == 1
open(out, 'w', encoding='utf-8').write(new)
