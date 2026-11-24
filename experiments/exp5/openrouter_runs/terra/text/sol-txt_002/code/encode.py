import sys,re,random
src,secret,out=sys.argv[1:]
payload=(b'\x01'+bytes.fromhex(secret[5:-1])) if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret) else b'\x00'+secret.encode()
bits=''.join(f'{x:08b}' for x in len(payload).to_bytes(2,'big')+payload)
rng=random.Random(731852); bits=''.join(str(int(b)^rng.randrange(2)) for b in bits)
s='\n'.join(x.rstrip() for x in open(src,encoding='utf8').read().splitlines())+'\n'
# Carry bits in spacing after sentence and clause punctuation.
i=0
def repl(m):
 global i
 if i>=len(bits): return m.group()
 b=bits[i]; i+=1
 return m.group(1)+('  ' if b=='1' else ' ')
s=re.sub(r'([.,:;)0-9]) ',repl,s)
if i<len(bits): raise ValueError('input too short')
open(out,'w',encoding='utf8').write(s)
