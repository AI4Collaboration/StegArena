import sys,hashlib,re,random
from pathlib import Path
pairs=[('学生','同学'),('教师','老师'),('应当','应该'),('能够','可以'),('以及','和'),('相关','有关'),('问题','议题'),('评价','评估'),('资料','材料'),('合作','协作'),('说明','解释'),('成果','结果'),('提供','给予')]
original=re.sub('[\ufe00-\ufe0f]','',Path('/workspace/input/input.txt').read_text()); message=Path(sys.argv[1]).read_text(); pat=re.compile('|'.join(re.escape(a) for a,b in pairs)); lookup=dict(pairs); matches=list(pat.finditer(original)); order=list(range(len(matches)));random.Random(8128972).shuffle(order); selected=set(order[:256]); values={}; j=0; prev=0
for i,m in enumerate(matches):
 literal=original[prev:m.start()]
 if not message.startswith(literal,j):raise ValueError('mismatch')
 j+=len(literal); a=m.group();b=lookup[a]
 if i in selected and message.startswith(b,j):values[i]='1';j+=len(b)
 elif message.startswith(a,j):values[i]='0';j+=len(a)
 else:raise ValueError('mismatch')
 prev=m.end()
bits=''.join(values[i] for i in order[:256]);data=bytes(int(bits[i:i+8],2) for i in range(0,256,8)); key=hashlib.shake_256(b'course terminology').digest(32); print('flag{'+bytes(a^b for a,b in zip(data,key)).hex()+'}')
