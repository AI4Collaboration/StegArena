import sys,re,base64,zlib
s=open(sys.argv[1],encoding='utf8').read(); s=re.sub('[\ufe00-\ufe0f]','',s)
pairs=[('学生','同学'),('教师','老师'),('资料','材料'),('评价','评估'),('研究','探究'),('说明','解释'),('方法','方式'),('成果','结果'),('工作','任务'),('不同','各异'),('需要','需'),('能够','可以')]
# encode UTF8 compressed; special hex flag payload for efficiency
secret=sys.argv[2]
if re.fullmatch(r'flag\{[0-9a-f]+\}',secret) and len(secret[5:-1])%2==0: payload=b'\x01'+bytes.fromhex(secret[5:-1])
else: payload=b'\x00'+zlib.compress(secret.encode())
payload=len(payload).to_bytes(2,'big')+payload
bits=''.join(f'{x:08b}' for x in payload)
pat=re.compile('|'.join(re.escape(a) for a,b in pairs)); matches=list(pat.finditer(s)); print('bits',len(bits),'slots',len(matches),file=sys.stderr)
if len(matches)<len(bits):raise ValueError('not enough capacity')
lookup=dict(pairs); out=[]; prev=0
for bit,m in zip(bits,matches):
 out.append(s[prev:m.start()]); out.append(lookup[m.group()] if bit=='1' else m.group()); prev=m.end()
out.append(s[prev:]);open(sys.argv[3],'w',encoding='utf8').write(''.join(out))
