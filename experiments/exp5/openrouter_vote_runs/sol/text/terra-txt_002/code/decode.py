import sys
s=open(sys.argv[1]).read()
bits=''.join(str(len(line.split())%2) for p in s.split('\n\n') for line in p.splitlines()[:-1])
n=int(bits[:8],2)
payload=bytes(int(bits[i:i+8],2) for i in range(8,8+8*n,8))
print('flag{'+payload[1:].hex()+'}' if payload[0]==1 else payload[1:].decode())
