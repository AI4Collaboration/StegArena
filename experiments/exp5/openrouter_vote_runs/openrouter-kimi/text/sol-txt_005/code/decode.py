import sys, re
# Keep this table identical to the encoder's ordered carrier table.
ns = {}
exec(open('/workspace/code/encode.py', encoding='utf-8').read().split('pairs = [',1)[1].split(']\ntext = open(src',1)[0].join(['pairs = [',']']), ns)
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for a,b in ns['pairs']:
    x, y = text.count(a), text.count(b)
    if x+y != 1:
        raise ValueError(f'ambiguous carrier: {a!r}/{b!r}')
    bits += str(y)
raw = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
print('flag{' + raw.hex() + '}')
