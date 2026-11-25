import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('1' if c=='\ufe0f' else '0' for c in s if c in ('\ufe0e','\ufe0f')); d=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8));print(d[:70].decode())
