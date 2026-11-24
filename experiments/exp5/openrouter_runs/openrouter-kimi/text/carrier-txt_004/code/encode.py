import sys,re
src,secret,out=sys.argv[1:];text=open(src,encoding='utf-8').read();m=re.fullmatch(r'flag\{([0-9a-f]+)\}',secret);assert m
bits=''.join(f'{b:08b}' for b in bytes.fromhex(m.group(1)));pos=[i for i,c in enumerate(text) if c=='、'];assert len(pos)>=len(bits)
r=[];last=0
for n,i in enumerate(pos[:len(bits)]):
 r.append(text[last:i]);r.append('、' if bits[n]=='0' else '，');last=i+1
r.append(text[last:]);open(out,'w',encoding='utf-8').write(''.join(r))
