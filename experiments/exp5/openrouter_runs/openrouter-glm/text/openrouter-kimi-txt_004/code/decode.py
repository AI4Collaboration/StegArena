import sys, unicodedata
text=open(sys.argv[1],encoding='utf-8').read()
bits=[]
for c in text:
    d=unicodedata.decomposition(c)
    if c in '\u3099\u309A':
        bits.append('1')
    elif d and len(d.split())==2 and d.split()[1] in ('3099','309A'):
        bits.append('0')
s=''.join(bits)[:256]
hexpart=''.join(f'{int(s[i:i+4],2):x}' for i in range(0,256,4))
print('flag{'+hexpart+'}')
