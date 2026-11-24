import sys
data = open(sys.argv[1],encoding='utf-8').read()
bits=''
for c in data:
    if c=='\u3000': bits+='0'
    elif c=='\t': bits+='1'
idx = bits.find('0'*8)
if idx!=-1: bits = bits[:idx]
b = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
print(b.decode('utf-8'))
