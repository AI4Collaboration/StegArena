import sys,re,hashlib,random
src,secret,out=sys.argv[1:]
parts=open(src).read().split('\n\n')
bits=''.join(f'{x:08b}' for x in secret.encode())
# Encode compact flag hex, 256 bits in 26 paragraphs using hash rejection over sentence permutations.
bits=''.join(f'{x:08b}' for x in bytes.fromhex(secret[5:-1]))+'0000'
rng=random.Random(7193)
for i in range(26):
    sentences=re.split(r'(?<=[.!?])\s+',parts[i+2])
    target=int(bits[i*10:i*10+10],2)
    # permutation space sometimes small; punctuation variants provide additional natural choices
    for attempt in range(1000000):
        ss=sentences[:];rng.shuffle(ss)
        candidate=ss[0]
        for sentence in ss[1:]:
            if rng.random()<0.5 and candidate.endswith('.'):
                candidate=candidate[:-1]+'; '+sentence[0].lower()+sentence[1:]
            else:candidate+=' '+sentence
        # Preserve language while varying paragraph indentation (not needed with enough permutations)
        # optional typographic choice for Russian е/ё
        candidate=candidate.replace('е','ё',0)
        if int.from_bytes(hashlib.sha256(candidate.encode()).digest()[:2],'big')>>6==target:
            parts[i+2]=candidate;break
    else:raise ValueError('no candidate '+str(i))
open(out,'w').write('\n\n'.join(parts))
