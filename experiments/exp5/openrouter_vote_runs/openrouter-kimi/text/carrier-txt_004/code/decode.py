import sys
s=open(sys.argv[1],encoding='utf-8').read()
bits=''.join('0' if c=='\u200b' else '1' for c in s if c in '\u200b\u200c')
data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
print(data.split(b'\0')[0].decode())
