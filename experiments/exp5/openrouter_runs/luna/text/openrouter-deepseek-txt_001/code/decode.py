import sys
s=open(sys.argv[1],encoding='utf-8').read(); bits=[]; i=0
while i<len(s):
 if s[i]=='\u2060':
  bits.append('1'); i+=1
  if i<len(s) and s[i]==' ': i+=1
 elif s[i]==' ': bits.append('0'); i+=1
 else: i+=1
out=bytearray()
for i in range(0,len(bits)-15,8):
 if ''.join(bits[i:i+16])=='1111111111111110': break
 out.append(int(''.join(bits[i:i+8]),2))
print(out.decode())
