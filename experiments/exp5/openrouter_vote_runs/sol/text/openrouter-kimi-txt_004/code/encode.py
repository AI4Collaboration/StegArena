import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf-8').read()
s=re.sub(r'(?<=[、。]) +','',s)
payload=bytes.fromhex(secret.removeprefix('flag{').removesuffix('}'))
bits=''.join(f'{b:08b}' for b in payload)
idx=0
lines=[]
for para in s.splitlines():
 while len(para)>55:
  n=48+int(bits[idx:idx+3].ljust(3,'0'),2) if idx<len(bits) else 52
  if idx<len(bits):idx+=3
  lines.append(para[:n]);para=para[n:]
 lines.append(para)
 lines.append('')
assert idx>=len(bits)
open(out,'w',encoding='utf-8').write('\n'.join(lines)+'\n')
