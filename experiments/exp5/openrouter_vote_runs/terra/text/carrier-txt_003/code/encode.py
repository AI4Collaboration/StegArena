import sys,re,base64
s=open(sys.argv[1],encoding='utf8').read(); secret=sys.argv[2]; m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
data=b'\x01'+bytes.fromhex(m.group(1)) if m else b'\x00'+secret.encode()
token=base64.urlsafe_b64encode(data).decode().rstrip('=')
s=s.replace('此致\n','相关教学研讨资料汇总（校内共享）：https://docs.qq.com/doc/'+token+'\n\n此致\n')
open(sys.argv[3],'w',encoding='utf8').write(s)
