import sys,re,zlib
s=open(sys.argv[1],encoding='utf8').read(); pairs=[('学生','同学'),('教师','老师'),('资料','材料'),('评价','评估'),('研究','探究'),('说明','解释'),('方法','方式'),('成果','结果'),('工作','任务'),('不同','各异'),('需要','需'),('能够','可以')]
# compare with original to avoid collisions from pre-existing synonyms
orig=re.sub('[\ufe00-\ufe0f]','',open('/workspace/input/input.txt',encoding='utf8').read())
pat=re.compile('|'.join(re.escape(a) for a,b in pairs)); lookup=dict(pairs); bits=''; p=0;q=0
for m in pat.finditer(orig):
 literal=orig[p:m.start()]; assert s[q:q+len(literal)]==literal; q+=len(literal)
 a=m.group(); b=lookup[a]
 if s.startswith(a,q):bits+='0'; q+=len(a)
 elif s.startswith(b,q):bits+='1'; q+=len(b)
 else: raise ValueError('mismatch')
 p=m.end()
 if len(bits)>=16:
  n=int(bits[:16],2)
  if len(bits)>=16+8*n:break
raw=bytes(int(bits[i:i+8],2) for i in range(16,16+8*n,8))
print('flag{'+raw[1:].hex()+'}' if raw[0]==1 else zlib.decompress(raw[1:]).decode())
