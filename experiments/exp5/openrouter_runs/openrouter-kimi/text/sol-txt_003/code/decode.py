import sys
lines=open(sys.argv[1],encoding='utf-8').read().splitlines()
bits=''.join(f'{len(x)%4:02b}' for x in lines if x)
n=int(bits[:16],2)
print(bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8)).decode())
