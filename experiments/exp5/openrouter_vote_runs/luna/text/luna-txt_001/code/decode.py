import sys
s=open(sys.argv[1],encoding='utf8').read(); n=70*8
bits=''.join('1' if c=='\u200b' else '0' for c in s if c=='\u200b')
# zeros are implicit at the same deterministic boundaries in source, known via cleaned content
clean=s.replace('\u200b',''); step=max(1,len(clean)//n); pts=[min(i*step,len(clean)-1) for i in range(n)]
positions=[]; seen=0
for i,c in enumerate(s):
 if c!='\u200b': seen+=1
 else: positions.append(seen)
bits=''.join('1' if p in set(positions) else '0' for p in pts)
print(bytes(int(bits[i:i+8],2) for i in range(0,n,8)).decode())
