import sys,re
exec(open('/workspace/code/encode.py').read().split("src,secret,out=")[0])
s=open(sys.argv[1]).read(); bits=''.join('0' if x.group().lower()==a else '1' for a,b in pairs for x in [re.search(r'\b'+re.escape(x.group())+r'\b',x.group())] ) if False else ''
# scan all vocabulary in textual order
vocab={w:str(i&1) for i,p in enumerate(pairs) for w in p}
# Correct bit is membership in first/second component
vocab={}
for a,b in pairs:
 vocab.setdefault(a,'0');vocab.setdefault(b,'1')
toks=re.findall(r'\b('+'|'.join(map(re.escape,sorted(vocab,key=len,reverse=True)))+r')\b',s,re.I)
bits=''.join(vocab[x.lower()] for x in toks)
n=int(bits[:16],2);print(bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8)).decode())
