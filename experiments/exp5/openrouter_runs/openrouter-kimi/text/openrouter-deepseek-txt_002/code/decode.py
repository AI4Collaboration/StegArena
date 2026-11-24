import sys,re
text=open(sys.argv[1],encoding='utf-8').read()
forms={
'und':['und','sowie','und auch','sowie auch','und zugleich','sowie zugleich','und darüber hinaus','sowie darüber hinaus'],
'die':['die','jene','welche','sämtliche'],
'der':['der','jener','welcher','dieser']}
rev={v:(k,i,(len(f)-1).bit_length()) for k,f in forms.items() for i,v in enumerate(f)}
pat=r'sowie darüber hinaus|und darüber hinaus|sowie zugleich|und zugleich|sowie auch|und auch|sowie|und|sämtliche|welche|jene|die|welcher|jener|dieser|der'
bits=''
for m in re.finditer(pat,text):
 k,i,n=rev[m.group()];bits+=f'{i:0{n}b}'
 if len(bits)>=16 and len(bits)>=16+int(bits[:16],2)*8: break
n=int(bits[:16],2)
print(bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8)).decode())
