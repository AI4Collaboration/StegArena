import re
pairs=[('学生','同学'),('教师','老师'),('资料','材料'),('应当','应该'),('能够','可以'),('研究','探究'),('说明','解释'),('要求','规定'),('方式','办法')]
lookup=dict(pairs); pattern=re.compile('|'.join(lookup))
def original():
 s=open('/workspace/input/input.txt',encoding='utf8').read();return re.sub(r'\nReference identifier \(Base64\):[^\n]*\n?', '\n', s)
def positions(s):return list(pattern.finditer(s))[:256]
