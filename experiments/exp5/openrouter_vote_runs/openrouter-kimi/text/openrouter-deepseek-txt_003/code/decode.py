import sys,zlib
s=open(sys.argv[1],encoding='utf-8',newline='').read();bits=''.join('0' if c=='\r' else '1' for c in s if c in '\r\v');n=int(bits[:16],2);print(zlib.decompress(bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8)),-15).decode())
