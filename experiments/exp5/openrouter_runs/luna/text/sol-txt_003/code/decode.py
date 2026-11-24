import sys
s=open(sys.argv[1],encoding='utf8').read(); t=s.rsplit('\n',1)[-1].strip('\r\n'); b=''.join('1' if x=='\t' else '0' for x in t)
print(bytes(int(b[i:i+8],2) for i in range(0,len(b)-7,8)).decode(),end='')
