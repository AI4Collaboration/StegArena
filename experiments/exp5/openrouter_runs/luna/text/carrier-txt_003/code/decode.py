import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join({'\ufe00':'0','\ufe01':'1'}[c] for c in s if c in ('\ufe00','\ufe01'))[:256]
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
