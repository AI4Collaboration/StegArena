import sys
lines=open(sys.argv[1]).read().splitlines()
bits=''.join(str(len(x)%2) for x in lines[:256])
b=bytes(int(bits[i:i+8],2) for i in range(0,256,8))
print('flag{'+b.hex()+'}')
