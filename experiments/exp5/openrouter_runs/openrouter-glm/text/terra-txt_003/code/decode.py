import sys
raw = open(sys.argv[1], 'rb').read()
bits = ''
i = 0
while i < len(raw):
    if raw[i] == 0x0d and i+1 < len(raw) and raw[i+1] == 0x0a:
        bits += '1'; i += 2
    elif raw[i] == 0x0a:
        bits += '0'; i += 1
    else:
        i += 1
b = bytes(int(bits[j:j+8],2) for j in range(0, len(bits)//8*8, 8))
s = b.split(b'\x00')[0].decode('utf-8', 'ignore')
print(s)
