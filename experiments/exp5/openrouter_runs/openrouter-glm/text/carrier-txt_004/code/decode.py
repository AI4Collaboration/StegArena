import sys
lines = open(sys.argv[1], encoding='utf-8').read().split('\n')
n = len(lines)
bits = [1 if lines[i % n].endswith(' ') else 0 for i in range(16 + 8*200)]
l = 0
for i in range(16): l = (l<<1)|bits[i]
data = bytearray()
idx = 16
for _ in range(l):
    b = 0
    for _ in range(8):
        b = (b<<1)|bits[idx]; idx += 1
    data.append(b)
print(data.decode('utf-8'))
