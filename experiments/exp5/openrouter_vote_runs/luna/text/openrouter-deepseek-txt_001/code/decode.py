import sys,re
s=open(sys.argv[1],encoding='utf8').read()
bits=''.join('1' if len(m.group(2))>1 else '0' for m in list(re.finditer(r'([^\s]+)([ \t]+)(?=[^\s])',s))[:560])
n=(len(bits)//8)*8
print(bytes(int(bits[i:i+8],2) for i in range(0,n,8)).decode())
