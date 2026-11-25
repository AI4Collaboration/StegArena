import sys,re
s=open(sys.argv[1],encoding='utf-8').read(); bits=''.join('1' if len(m.group(0))==2 else '0' for m in re.finditer(r'(?<=[。！？、，；：]) +',s))
n=int(bits[:16],2); print(bytes(int(bits[i:i+8],2) for i in range(16,16+8*n,8)).decode())
