import sys
text = open(sys.argv[1], encoding='utf-8').read()
variants = '。．.․'
bits = ''.join(f'{variants.index(c):02b}' for c in text if c in variants)[:256]
assert len(bits) == 256
value = ''.join(f'{int(bits[i:i+4],2):x}' for i in range(0,256,4))
print('flag{' + value + '}')
