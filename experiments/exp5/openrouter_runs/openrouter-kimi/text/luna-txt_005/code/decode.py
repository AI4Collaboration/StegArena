import re, sys
text = open(sys.argv[1], encoding='utf-8').read()
match = re.search(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])', text)
if not match:
    raise ValueError('token not found')
print('flag{' + match.group() + '}')
