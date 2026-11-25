import sys,re,math,hashlib
pairs=[l.split('|') for l in open('/workspace/code/pairs.txt',encoding='utf8').read().splitlines() if '|' in l];seen=set();clean=[]
for a,b in pairs:
 if a==b or a in seen or b in seen:continue
 clean.append((a,b));seen.update((a,b))
p=re.compile(r'(?<!\w)(?:'+'|'.join(re.escape(x) for x in sorted(seen,key=len,reverse=True))+r')(?!\w)',re.I); lookup={v:(a,b) for a,b in clean for v in (a,b)}
s=open(sys.argv[1],encoding='utf8').read();ms=list(p.finditer(s));n=len(ms);k=90
secret=sys.argv[2];assert re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret);v=int(secret[5:-1],16)^int.from_bytes(hashlib.sha256(b'variant7').digest(),'big');assert v<math.comb(n,k)
chosen=[];x=n
for j in range(k,0,-1):
 while math.comb(x-1,j)>v:x-=1
 x-=1;chosen.append(x);v-=math.comb(x,j)
chosen=set(chosen); parts=[];last=0
for i,m in enumerate(ms):
 a,b=lookup[m.group().lower()];word=(a,b)[i in chosen];word=word.capitalize() if m.group()[0].isupper() else word;parts.extend((s[last:m.start()],word));last=m.end()
parts.append(s[last:]);open(sys.argv[3],'w',encoding='utf8').write(''.join(parts))
