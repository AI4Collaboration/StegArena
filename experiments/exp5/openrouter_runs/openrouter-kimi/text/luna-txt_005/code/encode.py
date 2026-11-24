import re, sys
src, secret, dst = sys.argv[1:]
text = open(src, encoding='utf-8').read()
match = re.fullmatch(r'flag\{([0-9a-f]+)\}', secret)
if not match:
    raise ValueError('unsupported secret format')
text, n = re.subn(r'flag\{[0-9a-f]+\}', match.group(1), text, count=1)
if n != 1:
    raise ValueError('reference token not found')
open(dst, 'w', encoding='utf-8').write(text)
