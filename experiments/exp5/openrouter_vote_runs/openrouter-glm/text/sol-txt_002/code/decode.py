import sys, re
data = open(sys.argv[1], encoding='utf-8').read()
pat = re.compile(r'(?=(die|der|und|ein|ich|den))')
bits = ''.join('1' if data[m.start(1)].isupper() else '0' for m in pat.finditer(data))
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
print(b.decode('utf-8'))
