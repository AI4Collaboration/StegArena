import sys
s=open(sys.argv[1],encoding='utf8').read()
bits=''.join('1' if x=='\u200b' else '0' for x in s if x in ('\u200b','\u2060'))
d=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)).decode()
print(d)
