import sys,re,base64
s=open(sys.argv[1]).read(); p=re.findall(r'<!-- (.*?) -->',s)[-1]; print(base64.b85decode(p).decode())
