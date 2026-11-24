import sys,random
s=open(sys.argv[1]).read();bits=[];i=0
while i<len(s):
 if s[i] in 'äöüÄÖÜ':bits.append('0')
 elif s[i] in 'aouAOU' and i+1<len(s) and s[i+1]=='\u0308':bits.append('1');i+=1
 i+=1
rng=random.Random(77831);positions=list(range(len(bits)));rng.shuffle(positions)
for _ in positions:rng.randrange(2)
result=''.join(str(int(bits[positions[k]])^rng.randrange(2)) for k in range(256))
print('flag{'+f'{int(result,2):064x}'+'}')
