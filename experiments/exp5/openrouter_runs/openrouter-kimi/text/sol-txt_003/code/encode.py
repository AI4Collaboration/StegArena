import sys, random
src, secret, dst = sys.argv[1:]
text = ''.join(open(src, encoding='utf-8').read().split())
data = secret.encode()
bits = ''.join(f'{b:08b}' for b in len(data).to_bytes(2,'big') + data)
vals = [int(bits[i:i+2],2) for i in range(0,len(bits),2)]
r = random.Random(42); pos=0; lines=[]
for v in vals:
    target = r.randrange(18,55)
    target += (v-target)%4
    if pos+target > len(text): target=len(text)-pos
    lines.append(text[pos:pos+target]);pos+=target
while pos<len(text):
    lines.append(text[pos:pos+35]);pos+=35
lines=[x for x in lines if x]
for i in range(len(lines)):
    if len(lines[i])<18:lines[i]+='。'*(18-len(lines[i]))
while len(lines)<len(vals):
    v=vals[len(lines)]; n=25+(v-25)%4;lines.append('。'*n)
open(dst,'w',encoding='utf-8').write('\n'.join(lines)+'\n')
