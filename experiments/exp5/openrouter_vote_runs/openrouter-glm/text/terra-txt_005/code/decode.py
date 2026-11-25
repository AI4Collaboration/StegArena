import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for m in re.finditer(r'(?<=[.!?;:,])(\s+)', text):
    s = m.group(1)
    if '\n' in s: continue
    bits += '1' if len(s)>=2 else '0'
bits = bits[:len(bits)//8*8]
b = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
print(b.decode('utf-8'))
