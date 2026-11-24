import sys
s=open(sys.argv[1],encoding='utf-8').read(); a=s.split('\u200b',1)[1].split('\u2060',1)[0]
bits=''.join('0' if c=='\u200b' else '1' for c in a)
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
