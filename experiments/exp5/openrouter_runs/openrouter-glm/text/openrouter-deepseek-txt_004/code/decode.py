import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits=''
for ch in text:
    if len(ch) > 1 and 0x3040 <= ord(ch[0]) <= 0x30FF:
        bits += '1'
if bits[0]=='1':
    data = bytes(int(bits[1+i*8:9+i*8],2) for i in range(32))
    print('flag{' + data.hex() + '}')
else:
    n = int(bits[1:17],2)
    data = bytes(int(bits[17+i*8:25+i*8],2) for i in range(n))
    print(data.decode('utf-8'))
