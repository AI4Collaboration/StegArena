import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''.join('1' if ch == '\u2009' else '0' for ch in text if ch == ' ' or ch == '\u2009')
data = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits)-7, 8))
data = bytes(b ^ ((i * 73 + 41) & 255) for i, b in enumerate(data))
end = data.find(b'}')
if end >= 0:
    data = data[:end+1]
print(data.decode('utf-8'))
