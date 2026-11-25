import sys,re,math,hashlib
pairs=[l.split('|') for l in open('/workspace/code/pairs.txt',encoding='utf8').read().splitlines() if '|' in l];seen=set();clean=[]
for a,b in pairs:
 if a==b or a in seen or b in seen:continue
 clean.append((a,b));seen.update((a,b))
p=re.compile(r'(?<!\w)(?:'+'|'.join(re.escape(x) for x in sorted(seen,key=len,reverse=True))+r')(?!\w)',re.I); lookup={v:i for a,b in clean for i,v in enumerate((a,b))}
chosen=[i for i,m in enumerate(p.finditer(open(sys.argv[1],encoding='utf8').read())) if lookup[m.group().lower()]];assert len(chosen)==90,len(chosen)
v=sum(math.comb(x,j) for j,x in enumerate(chosen,1)); v ^= int.from_bytes(hashlib.sha256(b'variant7').digest(),'big'); print('flag{'+v.to_bytes(32,'big').hex()+'}')
