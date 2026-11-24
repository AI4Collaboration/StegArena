import sys,re
src,secret,out=sys.argv[1:]
data=bytes.fromhex(secret[5:-1]);bits=f'{len(data):08b}'+''.join(f'{b:08b}' for b in data)
result=[];i=0
for para in re.split(r'\n\s*\n',open(src).read().strip()):
    words=para.split()
    while words:
        opts=[]
        for n in range(1,len(words)+1):
            line=' '.join(words[:n])
            if len(line)>58:break
            if 34<=len(line)<=58 and (i>=len(bits) or len(line)%2==int(bits[i])):opts.append((abs(len(line)-49),n,line))
        if opts:
            _,n,line=min(opts);i+=1
        else:
            n=1
            while n<len(words) and len(' '.join(words[:n+1]))<34:n+=1
            line=' '.join(words[:n])
        result.append(line);words=words[n:]
    result.append('')
assert i>=len(bits),(i,len(bits))
open(out,'w').write('\n'.join(result)+'\n')
