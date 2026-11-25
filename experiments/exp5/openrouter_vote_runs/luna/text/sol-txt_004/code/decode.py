import sys
s=open(sys.argv[1],encoding='utf8').read().splitlines(); bits=[]
for line in s:
 if len(line)==8 and set(line)<= {' ','\t'}: bits.extend('1' if c=='\t' else '0' for c in line)
b=bytearray()
for i in range(0,len(bits)-7,8):
 x=int(''.join(bits[i:i+8]),2)
 if not x:break
 b.append(x)
print(b.decode(),end='')
