import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data)
per = 8
need = -(-len(bits)//per)
lines = [l for l in text.split("\n") if l.strip()]
while len(lines) < need:
    lines.append('')
for i in range(need):
    chunk = bits[i*per:(i+1)*per].ljust(per,'0')
    lines[i] = lines[i] + ' '*(int(chunk,2)+1)
open(out,'w',encoding='utf-8').write('\n'.join(lines) + '\n')
