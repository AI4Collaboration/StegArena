import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join('1' if c=='е' else '0' for c in s if c in ('е','e'))[:560]; raw=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)); x=raw.find(b'flag{'); y=raw.find(b'}',x); print(raw[x:y+1].decode())
