#!/usr/bin/env python3
import sys,zlib
src,secret,dst=sys.argv[1:4]
text=open(src,encoding='utf-8',newline='').read()
lines=text.splitlines(keepends=True)
data=zlib.compress(secret.encode(),9)
bits=''.join(f'{b:08b}' for b in data)
out=[];pos=0
for line in lines:
 ending=''
 if line.endswith('\r\n'):line,ending=line[:-2],'\r\n'
 elif line.endswith(('\n','\r')):line,ending=line[:-1],line[-1]
 line=line.rstrip(' \t')
 chunk=bits[pos:pos+16];pos+=16
 out.append(line+''.join('\u2060' if b=='1' else '\ufeff' for b in chunk)+ending)
open(dst,'w',encoding='utf-8',newline='').write(''.join(out))
