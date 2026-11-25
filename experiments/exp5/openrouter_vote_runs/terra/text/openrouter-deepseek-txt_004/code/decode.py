import sys
s=open(sys.argv[1],encoding='utf-8').read(); a=[i for i,c in enumerate(s) if '\u4e00'<=c<='\u9fff']
# secret length is encoded in the first 16 indexed positions; solve total length by testing candidates
for n in range(1,257):
 total=16+8*n
 if total>len(a):break
 bits=''.join('1' if a[(i*len(a))//total]+1<len(s) and s[a[(i*len(a))//total]+1]=='\ufe00' else '0' for i in range(total))
 if int(bits[:16],2)!=n:continue
 try:
  x=bytes(int(bits[i:i+8],2) for i in range(16,total,8)).decode()
  if x.isprintable(): print(x);break
 except UnicodeDecodeError:pass
else: raise ValueError('not found')
