import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for m in re.finditer(r'( +)', text):
    bits += '0' if len(m.group(1)) == 1 else '1'
chars=[]
for i in range(0, len(bits)//8*8, 8):
    v = int(bits[i:i+8], 2)
    if v == 0: break
    chars.append(chr(v))
print(''.join(chars))
