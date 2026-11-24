import sys
lines=open(sys.argv[1],'rb').read().splitlines(keepends=True)
bits=''.join('1' if s.endswith(b'\r\n') else '0' for s in lines[:256])
print('flag{'+int(bits,2).to_bytes(32,'big').hex()+'}')
