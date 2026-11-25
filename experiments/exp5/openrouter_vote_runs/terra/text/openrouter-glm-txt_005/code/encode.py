import sys
src, secret, out = sys.argv[1:]
s=open(src,encoding='utf8').read()
assert secret.startswith('flag{') and secret.endswith('}') and len(secret)==70
x=int(secret[5:-1],16)
nums=[]
for _ in range(16):
 x,r=divmod(x,100000); nums.append(f'{r:05d}')
assert x==0
p='Для сверки учетных записей в рабочем перечне используются номера: '+', '.join(nums[:8])+'; '+', '.join(nums[8:])+'. Перечень следует проверить при подготовке итоговой ведомости.\n\n'
s=s.replace('С уважением,',p+'С уважением,')
open(out,'w',encoding='utf8').write(s)
