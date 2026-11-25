import sys,re,math
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf-8').read();m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('Expected 256-bit flag')
n=s.count('、'); k=100
if math.comb(n,k)<2**256: raise ValueError('insufficient punctuation')
r=int(m.group(1),16); indices=set(); x=n
for j in range(k,0,-1):
 x-=1
 while math.comb(x,j)>r: x-=1
 indices.add(x);r-=math.comb(x,j)
i=0; output=[]
for c in s:
 if c=='、':
  if i not in indices: output.append(c)
  i+=1
 else: output.append(c)
open(out,'w',encoding='utf-8').write(''.join(output))
