import sys
exec(open('/workspace/code/encode.py').read().split("pos=[]")[0].replace("src,secret,dst=sys.argv[1:]","").replace("t=open(src,encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]))", "t=open(sys.argv[1],encoding='utf8').read()"))
pos=[]
for a,b in pairs:
 for w,v in ((a,'0'),(b,'1')):
  i=0
  while (j:=t.find(w,i))>=0:pos.append((j,v,len(w)));i=j+len(w)
pos.sort(key=lambda x:(x[0],-x[2]));sel=[];end=-1
for x in pos:
 if x[0]>=end:sel.append(x);end=x[0]+x[2]
bits=''.join(x[1] for x in sel[:256]);print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
