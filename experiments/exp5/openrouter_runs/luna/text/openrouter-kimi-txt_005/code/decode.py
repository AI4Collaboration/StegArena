import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=[]; i=0
while i<len(s):
 if s[i]==' ':
  j=i
  while j<len(s) and s[j]==' ': j+=1
  bits.append('1' if j-i>=2 else '0'); i=j
 else: i+=1
bits=''.join(bits)[:560]
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
