import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for ch in text:
    if ch == ',':
        bits += '0'
    elif ch == '\u060c':
        bits += '1'
    if len(bits) % 8 == 0 and len(bits) >= 16 and bits[-16:] == '0'*16:
        break
by = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits)-16, 8))
print(by.decode('utf-8'))
