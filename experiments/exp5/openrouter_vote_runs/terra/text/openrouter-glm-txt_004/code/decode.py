import sys,math
original=open('/workspace/input/input.txt',encoding='utf-8').read(); message=open(sys.argv[1],encoding='utf-8').read(); i=0; n=0; removed=[]
for c in original:
 if c=='、':
  if i<len(message) and message[i]=='、': i+=1
  else: removed.append(n)
  n+=1
 else:
  if i>=len(message) or message[i]!=c: raise ValueError('cover mismatch')
  i+=1
if len(removed)!=100 or i!=len(message): raise ValueError('invalid message')
r=sum(math.comb(x,j) for j,x in enumerate(removed,1))
print('flag{'+r.to_bytes(32,'big').hex()+'}')
