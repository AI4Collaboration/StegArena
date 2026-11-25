import sys
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf8').read().rstrip('\n')
bits=''.join(f'{x:08b}' for x in secret.encode())+'00000000'
# preserve document content; data represented by trailing spaces/tabs on blank lines
with open(out,'w',encoding='utf8',newline='') as f:
 f.write(s+'\n')
 for i in range(0,len(bits),8): f.write(''.join('\t' if x=='1' else ' ' for x in bits[i:i+8])+'\n')
