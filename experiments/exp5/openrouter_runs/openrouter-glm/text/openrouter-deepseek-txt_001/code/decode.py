import sys
t=open(sys.argv[1]).read()
bits=''
i=0
while i<len(t):
    if t[i]=='.':
        j=i+1
        if j<len(t) and t[j]==' ':
            bits+='1'; i=j+1
        else:
            bits+='0'; i=j+1
    else:
        i+=1
s=''.join(chr(int(bits[k:k+8],2)) for k in range(0,len(bits)//8*8,8))
print(s)
