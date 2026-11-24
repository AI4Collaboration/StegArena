import sys
text=open(sys.argv[1]).read()
bits=''.join(str(len(line.split())%2) for para in text.strip().split('\n\n') for line in para.splitlines()[:-1])[:256]
print('flag{'+bytes(int(bits[i:i+8],2)^0xa7 for i in range(0,256,8)).hex()+'}')
