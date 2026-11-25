import sys
lines = open(sys.argv[1], encoding='utf-8').read().split('\n')
bits = ''
for line in lines:
    j = len(line)
    while j > 0 and line[j-1] in ' \t':
        j -= 1
    tail = line[j:]
    bits += ''.join('1' if c == ' ' else '0' for c in tail)
n = len(bits) - len(bits) % 8
data = bytes(int(bits[i:i+8], 2) for i in range(0, n, 8))
print(data.decode('utf-8', errors='ignore'))
