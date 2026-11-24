import sys, zlib
data = open(sys.argv[1], encoding='utf-8').read()
orig = open('/workspace/input/input.txt', encoding='utf-8').read()
bits = ''
for a, b in zip(data, orig):
    if a == b:
        continue
    bits += '1' if a == 'а' else '0'
    if len(bits) % 8 == 0 and bits.endswith('0'*8):
        break
by = bytes(int(bits[i:i+8],2) for i in range(0, len(bits), 8))
print(zlib.decompress(by).decode('utf-8'))
