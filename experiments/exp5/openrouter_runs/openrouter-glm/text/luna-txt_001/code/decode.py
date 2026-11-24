import sys,re
text=open(sys.argv[1]).read()
bits=[1 if m.group(0)[0].isupper() else 0 for m in re.finditer(r'\b[Tt]hat\b|\b[Aa]nd\b',text)]
l=0
for i in range(8): l|=bits[i]<<i
o=bytearray()
for j in range(l):
    v=0
    for k in range(8): v|=bits[8+8*j+k]<<k
    o.append(v)
print(o.decode())
