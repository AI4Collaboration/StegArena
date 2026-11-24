import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=[]
for i,c in enumerate(s[:-1]):
 if c in ' \u00a0' and s[i+1] not in '\n\r ': bits.append('1' if c=='\u00a0' else '0')
raw=bytes(int(''.join(bits[j:j+8]),2) for j in range(0,len(bits)-7,8)); print(raw.split(b'\0',1)[0].decode())
