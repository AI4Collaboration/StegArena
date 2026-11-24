import sys
s=open(sys.argv[1],encoding='utf-8').read();bits=''.join('0' if c=='、' else '1' for c in s if c in '、，')
b=bytes(int(bits[i:i+8],2) for i in range(0,256,8));print('flag{'+b.hex()+'}')
