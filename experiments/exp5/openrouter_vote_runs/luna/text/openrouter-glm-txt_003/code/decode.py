import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('1' if c=='\u3000' else '0' for c in s if c in (' ','\u3000'))
# remove original whitespace? only inserted spaces but source contains newlines only
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)).decode())
