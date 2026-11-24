import sys,hashlib,re,random
from pathlib import Path
src,secret,dst=sys.argv[1:]
s=re.sub('[\ufe00-\ufe0f]','',Path(src).read_text())
pairs=[('学生','同学'),('教师','老师'),('应当','应该'),('能够','可以'),('以及','和'),('相关','有关'),('问题','议题'),('评价','评估'),('资料','材料'),('合作','协作'),('说明','解释'),('成果','结果'),('提供','给予')]
pat=re.compile('|'.join(map(re.escape,dict(pairs)))); lookup=dict(pairs); matches=list(pat.finditer(s)); order=list(range(len(matches))); random.Random(8128972).shuffle(order)
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m:raise ValueError('expected 32-byte flag')
key=hashlib.shake_256(b'course terminology').digest(32); bits=''.join(f'{a^b:08b}' for a,b in zip(bytes.fromhex(m[1]),key));
if len(matches)<len(bits):raise ValueError('too few positions')
chosen={order[i]:bits[i] for i in range(len(bits))}; out=[]; prev=0
for i,m in enumerate(matches):
 out.append(s[prev:m.start()]);out.append(lookup[m.group()] if chosen.get(i)=='1' else m.group());prev=m.end()
out.append(s[prev:]);Path(dst).write_text(''.join(out))
