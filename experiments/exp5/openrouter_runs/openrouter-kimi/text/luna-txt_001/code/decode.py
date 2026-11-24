import sys
from pairs import PAIRS
text = open(sys.argv[1], encoding='utf-8').read()
bits=[]
for a,b in PAIRS:
    ca,cb=text.count(a),text.count(b)
    if ca+cb != 1: raise ValueError(f'carrier count {ca},{cb}: {a!r} / {b!r}')
    bits.append('1' if cb else '0')
h=''.join(f'{int("".join(bits[i:i+4]),2):x}' for i in range(0,len(bits),4))
print('flag{'+h[:64]+'}')
