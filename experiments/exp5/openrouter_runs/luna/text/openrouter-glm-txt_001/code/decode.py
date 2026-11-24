import sys,re
s=open(sys.argv[1],encoding='utf8').read()
bits=''.join('0' if len(m.group(2))==1 else '1' for m in re.finditer(r'([.!?])( +)(?=\S)',s))[:576]
if len(bits)!=576: raise SystemExit('insufficient encoded bits')
print(bytes(int(bits[i:i+8],2) for i in range(0,576,8)).decode(),end='')
