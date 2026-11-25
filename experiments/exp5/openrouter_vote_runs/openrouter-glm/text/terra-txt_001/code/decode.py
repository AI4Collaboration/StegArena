import sys, re
text=open(sys.argv[1]).read()
lines = text.split('\n')
bits=''
for ln in lines:
    if ln.endswith(' and and'): bits+='11'
    elif ln.endswith(' and'): bits+='10'
    else: bits+='00'
pat = re.compile(r'[^.!?]*[.!?]+|[^.!?]+$')
sents = [m.group(0) for m in pat.finditer(text)]
bits += ''.join(format(len(s.split())%4,'02b') for s in sents)
hexs=''.join(format(int(bits[i:i+4],2),'x') for i in range(0,len(bits)//4*4,4))
hexs = hexs.lstrip('0') or '0'
print('flag{'+hexs[:64]+'}')
