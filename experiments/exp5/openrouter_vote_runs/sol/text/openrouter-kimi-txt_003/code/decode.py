import sys,re,random
bits=''
for line in open(sys.argv[1]):
 m=re.fullmatch(r'\d+\s+(\d+)\.(\d\d)\s+(\d+)\.(\d\d)\s*',line)
 if m:bits+=str(int(m[2])%2)+str(int(m[4])%2)
mask=random.Random(873945);bits=''.join(str(int(b)^mask.randrange(2)) for b in bits)
n=int(bits[:16],2);print(bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8)).decode())
