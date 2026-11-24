import sys,base64,re
s=open(sys.argv[1],encoding='utf-8').read(); token=re.findall(r'<!-- ([A-Za-z0-9_-]+) -->',s)[-1]
c=base64.urlsafe_b64decode(token+'='*((-len(token))%4)); k=b'expedition'
print(bytes(b^k[i%len(k)] for i,b in enumerate(c)).decode(),end='')
