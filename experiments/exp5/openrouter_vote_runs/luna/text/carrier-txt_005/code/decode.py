import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('0' if c=='\ufe0e' else '1' for c in s if c in ('\ufe0e','\ufe0f')); bits=bits.split('1111111111111110')[0]; print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)).decode())
