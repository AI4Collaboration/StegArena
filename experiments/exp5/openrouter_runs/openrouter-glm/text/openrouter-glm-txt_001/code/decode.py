import sys, base64
text = open(sys.argv[1],encoding='utf-8').read()
bits = ''.join('1' if c=='\u00a0' else '0' for c in text if c in (' ','\u00a0'))
data = ''.join(chr(int(bits[i:i+8],2)) for i in range(0,len(bits)//8*8,8))
data = ''.join(c for c in data if c.isalnum() or c in '+/=')
print(base64.b64decode(data).decode())
