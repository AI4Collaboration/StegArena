import sys, re
t = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for m in re.finditer(r'([.,;:!?])( +)', t):
    bits += '1' if len(m.group(2)) == 2 else '0'
kind = bits[0]
bits = bits[1:]
nibbles = [int(bits[i:i+4], 2) for i in range(0, len(bits) - 3, 4)]
if kind == '0':
    hexs = ''.join(f'{n:x}' for n in nibbles)
    print('flag{' + hexs[:64] + '}')
else:
    bs = bytearray()
    for i in range(0, len(nibbles) - 1, 2):
        b = (nibbles[i] << 4) | nibbles[i+1]
        if b == 0:
            break
        bs.append(b)
    print(bs.decode('utf-8', 'replace'))
