import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits=''
for line in text.split('\n'):
    t = line.rstrip()
    for c in line[len(t):]:
        bits += '1' if c=='\t' else '0'
n = int(bits[:8],2)
hexs = ''.join(f'{int(bits[8+4*i:12+4*i],2):x}' for i in range(n))
print('flag{'+hexs+'}')
