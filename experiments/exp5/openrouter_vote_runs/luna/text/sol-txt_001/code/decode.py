import sys,re
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('0' if c=='\u200b' else '1' for c in s if c in ('\u200b','\u2060'))
data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)); m=re.search(rb'flag\{[0-9a-f]{64}\}',data)
if not m: raise SystemExit('not found')
print(m.group().decode())
