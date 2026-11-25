import sys
s=open(sys.argv[1],'rb').read().splitlines(keepends=True)
b=''.join('1' if l.endswith(b'\r\n') else '0' for l in s)[:256]
print('flag{'+bytes(int(b[i:i+8],2) for i in range(0,256,8)).hex()+'}')
