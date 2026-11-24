import sys
from common import original,positions,lookup
s=original();msg=open(sys.argv[1],encoding='utf8').read();bits=''
if len(s)!=len(msg):raise ValueError('length mismatch')
for m in positions(s):
 t=msg[m.start():m.end()]
 if t==m.group():bits+='0'
 elif t==lookup[m.group()]:bits+='1'
 else:raise ValueError('invalid message')
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
