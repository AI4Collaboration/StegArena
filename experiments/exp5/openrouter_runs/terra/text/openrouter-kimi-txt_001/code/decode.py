import sys
s=open(sys.argv[1]).read();bits=[]
for para in s.strip().split('\n\n'):
 lines=para.splitlines()
 for line in lines[:-1]:
  if len(bits)<256:bits.append('1' if len(line)>=50 else '0')
assert len(bits)==256
print('flag{'+format(int(''.join(bits),2),'064x')+'}')
