import sys,re
s=open(sys.argv[1],encoding='utf8').read(); vals=[len(x) for x in re.findall(r'(?<=\S) {1,4}(?=\S)',s)]; bits=''.join(f'{n-1:02b}' for n in vals); raw=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)); end=raw.find(b'}')
print(raw[:end+1].decode(),end='')
