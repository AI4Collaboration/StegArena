import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('1' if c=='\t' else '0' for c in s if c in ' \t'); n=len('flag{88618867c4edf3dcb809e69e79bfab61b6baed6b073f7d8131c89ec9e8335e8f}')*8
print(bytes(int(bits[i:i+8],2) for i in range(0,n,8)).decode(),end='')
