import sys
text = open(sys.argv[1], encoding='utf-8').read()
lines = text.split('\n')
bits = ''
for line in lines:
    stripped = line.rstrip()
    n = len(line) - len(stripped)
    if n == 0: continue
    if n >= 17: break
    
    bits += format(n-1,'04b')
b = bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
print(b.decode())
