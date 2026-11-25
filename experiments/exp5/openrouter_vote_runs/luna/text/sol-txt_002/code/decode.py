import sys
raw=open(sys.argv[1],'rb').read(); line=raw.split(b'\n')[-2]; bits=''.join('1' if x==9 else '0' for x in line if x in (9,32)); print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
