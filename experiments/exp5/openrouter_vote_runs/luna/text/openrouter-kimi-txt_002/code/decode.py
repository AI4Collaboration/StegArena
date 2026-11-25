import sys
lines=open(sys.argv[1],encoding='utf8').read().splitlines()
i=lines.index('PAYLOAD');bits=''.join('1' if x.startswith(' ') else '0' for x in lines[i+1:i+len(lines)])
b=bytearray()
for j in range(0,len(bits)-7,8):
 x=int(bits[j:j+8],2)
 if not x: break
 b.append(x)
print(b.decode())
