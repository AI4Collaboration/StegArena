import sys,re,hashlib,base64
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf-8').read()
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('expected 256-bit flag')
body=re.sub(r'^管理番号：.*$', '管理番号：2024-1022-01', s, count=1, flags=re.M)
key=hashlib.sha256(body.encode()).digest()
code=base64.urlsafe_b64encode(bytes(a^b for a,b in zip(bytes.fromhex(m.group(1)),key))).decode().rstrip('=')
s=body.replace('提出期限と承認の権限は、', '関連資料は https://docs.google.com/document/d/'+code+'A/edit にまとめます。提出期限と承認の権限は、',1)
open(out,'w',encoding='utf-8').write(s)
