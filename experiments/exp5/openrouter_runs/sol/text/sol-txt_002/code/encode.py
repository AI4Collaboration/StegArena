import sys,re,unicodedata,random
src,secret,out=sys.argv[1:];s=' '.join(open(src).read().split());m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m:raise ValueError('Expected identifier')
bits=''.join(f'{int(c,16):04b}' for c in m[1]);i=0;res=[];rng=random.Random(77831);positions=list(range(sum(c in 'äöüÄÖÜ' for c in s)));rng.shuffle(positions);values=[rng.randrange(2) for _ in positions]
for k,b in enumerate(bits):values[positions[k]]=int(b)^rng.randrange(2)
for c in s:
 if c in 'äöüÄÖÜ':
  res.append(unicodedata.normalize('NFD',c) if values[i]==1 else c);i+=1
 else:res.append(c)
if i<256:raise ValueError('Insufficient carrier')
open(out,'w').write(''.join(res)+'\n')
