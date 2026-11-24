import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for ch in text:
    if ch == '\u200b': bits += '0'
    elif ch == '\u200c': bits += '1'
b = bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
for i in range(len(b)):
    if b[i] == 0:
        print(b[:i].decode('utf-8')); break
