import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for c in text:
    if c == '的':
        bits += '0'
    elif c == '得':
        bits += '1'
by = bytearray()
for i in range(0, len(bits)-7, 8):
    b = int(bits[i:i+8], 2)
    if b == 0: break
    by.append(b)
print(by.decode('utf-8'))
