import sys,re
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('1' if m.group(1)=='\u00a0' else '0' for m in re.finditer(r'(?<=\S)([ \u00a0])(?=\S)',s)); data=bytearray()
for i in range(0,len(bits)-7,8):
 data.append(int(bits[i:i+8],2))
 if data.endswith(b'}'): break
print(data.decode())
