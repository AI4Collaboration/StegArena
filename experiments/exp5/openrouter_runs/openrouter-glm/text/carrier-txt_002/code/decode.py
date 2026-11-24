import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for m in re.finditer(r'(?<=\S)( +)(?=\S)', text):
    bits += '1' if len(m.group(1)) == 3 else '0'
n = len(bits)//8
b = bytes(int(bits[k*8:(k+1)*8],2) for k in range(n))
b = b.split(b'\x00')[0]
print(b.decode('utf-8'))
