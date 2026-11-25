import sys, base64
text = open(sys.argv[1]).read()
bits=''
for w in text.split(' '):
    bits += '1' if '\u200b' in w else '0'
    if bits[-8:]=='0'*8 and len(bits)>=8:
        break
bits=bits[:-8]
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
print(base64.b64decode(b).decode())
