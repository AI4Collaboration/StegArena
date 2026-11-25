import sys, re
data = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for l in data.split('\n'):
    for m in re.finditer(r'[ \t]+', l):
        for c in m.group(0):
            bits += '1' if c=='\t' else '0'
chars=[]
for i in range(0, len(bits)-7, 8):
    v = int(bits[i:i+8],2)
    if v==0: break
    chars.append(chr(v))
print(''.join(chars))
