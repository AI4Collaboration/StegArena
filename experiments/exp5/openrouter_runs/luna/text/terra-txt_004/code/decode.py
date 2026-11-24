import sys
s=open(sys.argv[1],encoding='utf-8').read()
a=s.find('\u2063'); b=s.find('\u2063',a+1)
bits=''.join('0' if c=='\u200b' else '1' for c in s[a+1:b] if c in '\u200b\u200c')
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
