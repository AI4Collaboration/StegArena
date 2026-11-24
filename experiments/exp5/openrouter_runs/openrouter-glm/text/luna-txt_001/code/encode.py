import sys,re
inp,secret,out=sys.argv[1],sys.argv[2],sys.argv[3]
data=secret.encode()
lb=[(len(data)>>i)&1 for i in range(8)]
bits=[]
for b in data:
    for i in range(8): bits.append((b>>i)&1)
bits=lb+bits
text=open(inp).read()
res=[]; pos=0; i=0
for m in re.finditer(r'\bthat\b|\band\b',text):
    if i>=len(bits): break
    res.append(text[pos:m.start()])
    res.append(m.group(0).capitalize() if bits[i] else m.group(0))
    i+=1; pos=m.end()
res.append(text[pos:])
if i<len(bits): raise SystemExit("not enough anchors")
open(out,'w').write(''.join(res))
