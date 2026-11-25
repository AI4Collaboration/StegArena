import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''.join('1' if c == 'n' else '0' for c in text if c in ('н', 'n'))
data = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
print(data.decode('utf-8'))
