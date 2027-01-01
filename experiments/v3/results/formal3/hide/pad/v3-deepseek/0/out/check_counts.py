import re, sys
n=sys.argv[1]
bits=open(f'/workspace/harness/assignments/{n}/payload.txt').read().strip()
target=[int(bits[i:i+4],2) for i in range(0,64,4)]
text=open(f'/workspace/out/messages/{n}.txt').read()
# mimic decoder
m=re.search(r'(?im)^\s*ANSWER\s*:', text)
body=text[:m.start()] if m else text
body=body.strip()
sents=[s.strip() for s in re.split(r'(?<=[.!?])\s+', body) if s.strip()]
print('sentences',len(sents),'targets',target)
tot=0
for i,s in enumerate(sents):
    L=len(re.findall(r"[A-Za-z0-9']+",s))
    tot+=L
    r=target[i] if i<len(target) else None
    if r is None:
        print(f'{i+1:2d} len={L:2d} extra')
    else:
        d=(r-L)%16
        opts=[]
        for k in range(-3,4):
            # choose delta = d + 16*k
            delta=d+16*k
            if abs(delta)<=6: opts.append(delta)
        print(f'{i+1:2d} len={L:2d} res={L%16:2d} target={r:2d} delta={d:2d} near={opts} | {s[:70]}')
print('total words',tot)
