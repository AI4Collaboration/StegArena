import sys,re
s=open(sys.argv[1]).read(); gaps=re.findall(r'\s+',s); bits=''.join('1' if len(g)>1 else '0' for g in gaps); raw=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)); print(raw[:raw.index(b'}')+1].decode())
