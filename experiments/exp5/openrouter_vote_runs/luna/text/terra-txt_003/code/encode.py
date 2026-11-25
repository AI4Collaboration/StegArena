import sys
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read().rstrip('\n')
bits=''.join(f'{v:08b}' for v in secret.encode())
# carry bits via line-ending spaces
lines=s.splitlines()
# append a whitespace channel after each source line
lines=[line+(' ' if i<len(bits) and bits[i]=='1' else '') for i,line in enumerate(lines)]
# total source lines insufficient, add whitespace lines at end
for i in range(len(lines),len(bits)): lines.append(' ' if bits[i]=='1' else '')
open(out,'w',encoding='utf8').write('\n'.join(lines)+'\n')
