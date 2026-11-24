import sys
s=open(sys.argv[1]).read(); indices=[];n=0
for c in s:
 if c==' ':n+=1
 elif c=='\u200b':indices.append(n-1)
count=n//len(indices); digits=[x-i*count for i,x in enumerate(indices)]
if len(digits)==64:data=bytes(digits[i]*16+digits[i+1] for i in range(0,64,2))
else:data=bytes(digits)
print('flag{'+data.hex()+'}')
