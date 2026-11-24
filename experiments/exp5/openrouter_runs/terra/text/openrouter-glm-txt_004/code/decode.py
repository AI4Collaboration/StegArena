import sys
body=open(sys.argv[1],encoding='utf-8').read().split('\n\n',1)[1]; bits=''
for p in body.split('\n\n'):
 for line in p.split('\n')[:-1]: bits+=f'{len(line)-32:05b}'
bits=bits[:256]
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
