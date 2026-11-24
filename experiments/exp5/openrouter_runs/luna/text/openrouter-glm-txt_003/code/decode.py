import sys,base64
s=open(sys.argv[1],encoding='utf8').read()
bits=''.join('0' if c=='\u200b' else '1' for c in s if c in '\u200b\u200c')
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-len(bits)%8,8))
t=b.decode()
print(base64.urlsafe_b64decode(t+'='*((-len(t))%4)).decode(),end='')
