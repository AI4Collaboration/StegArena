import sys,re,uuid
src,secret,out=sys.argv[1:];s=open(src,encoding='utf-8').read();m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m:raise ValueError('invalid secret')
h=m.group(1);a=str(uuid.UUID(h[:32]));b=str(uuid.UUID(h[32:]));s=re.sub(r'管理番号：flag\{[0-9a-f]+\}',f'文書ID：{a}\n案件ID：{b}',s,count=1)
open(out,'w',encoding='utf-8').write(s)
