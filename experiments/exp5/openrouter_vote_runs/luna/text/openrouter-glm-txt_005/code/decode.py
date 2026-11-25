import sys
s=open(sys.argv[1],encoding='utf8').read()
# hidden data represented by Latin characters amidst Cyrillic carrier
bits=[]
for c in s:
 if c in 'аерсхукмтв': bits.append('0')
 elif c in 'aepcx ykmtb'.replace(' ',''): bits.append('1')
# limit encoded payload chars
bits=bits[:len('flag{3c99f85cd4b25b4ec8e21451e7cf1055800e98f151e089b481e06fb7bbc51624}')*8]
print(bytes(int(''.join(bits)[i:i+8],2) for i in range(0,len(bits),8)).decode())
