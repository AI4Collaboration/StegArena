import sys,re,textwrap
src,secret,out=sys.argv[1:]
s=open(src).read()
if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret):
 data=b'\x01'+bytes.fromhex(secret[5:-1])
else:data=b'\x00'+secret.encode()
data=len(data).to_bytes(2,'big')+data
bits=''.join(f'{x:08b}' for x in data);bits+='0'*(-len(bits)%3)
words=s.split(); lines=[]; pos=0
for i in range(0,len(bits),3):
 n=12+int(bits[i:i+3],2)
 if pos+n>len(words):raise ValueError('Insufficient cover')
 lines.append(' '.join(words[pos:pos+n]));pos+=n
lines.extend(textwrap.wrap(' '.join(words[pos:]),width=100))
open(out,'w').write('\n'.join(lines)+'\n')
