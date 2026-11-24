import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for ch in text:
    if ch == 'o':
        bits += '1'
    elif ch == 'о':
        bits += '0'
    if len(bits) >= 8 and bits[-8:] == '00000000':
        bits = bits[:-8]
        break
s = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode('utf-8')
print(s)
