import sys
s=open(sys.argv[1],encoding='utf8').read(); z=s.rsplit('\u2063',1)[0].rsplit('\u2063',1)[-1]; bits=''.join('0' if c=='\u200b' else '1' for c in z if c in '\u200b1'); print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
