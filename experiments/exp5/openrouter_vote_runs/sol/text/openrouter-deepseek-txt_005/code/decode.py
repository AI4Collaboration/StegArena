import sys
text=open(sys.argv[1]).read()
lines=[line for para in text.strip().split('\n\n') for line in para.splitlines()[:-1]]
# Encoded lines meet the wrapping interval. Short paragraph tails are skipped.
bits=''.join(str(len(s)%2) for s in lines if 10<=len(s)<=500)
mode=int(bits[0]);n=int(bits[1:16],2)
data=bytes(int(bits[j:j+8],2) for j in range(16,16+n*8,8))
print('flag{'+data.hex()+'}' if mode else data.decode())
