import sys,hashlib
s=open(sys.argv[1],encoding='utf8').read(); out=[]; doubles=set(); i=0; p=0
while p<len(s):
 if s[p]==' ':
  if p+1<len(s) and s[p+1]==' ': doubles.add(i); p+=1
  i+=1
 out.append(s[p]); p+=1
base=''.join(out); n=0
for j in range(256): n=(n<<1)|int((2*j+1)*i//512 in doubles)
h=int.from_bytes(hashlib.sha256(base.encode()).digest(),'big'); key=int('fe1b2114e7a8dafe8da7f92d65efd4d4acfaeb35bd717a244d5a7bebaa8d6767',16)
print('flag{'+format(n^h^key,'064x')+'}')
