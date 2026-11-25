import sys,re
s=open(sys.argv[1],encoding='utf-8').read()
bits=''.join('1' if len(m.group())==2 else '0' for m in re.finditer(r'(?<=\S) {1,2}(?=\S)',s))
data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
secret=data.split(b'\0',1)[0].decode()
print(secret)
