import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for ch in text:
    if ch == '\u200b': bits += '0'
    elif ch == '\u200c': bits += '1'
chars = []
for j in range(0, len(bits)//8*8, 8):
    b = int(bits[j:j+8], 2)
    if b == 0: break
    chars.append(chr(b))
print(''.join(chars))
