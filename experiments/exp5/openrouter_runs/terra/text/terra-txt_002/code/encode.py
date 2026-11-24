import sys,re,unicodedata
src,secret,out=sys.argv[1:];s=open(src,encoding='utf-8').read();m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('Expected flag with 64 hexadecimal digits')
bits=''.join(f'{x:08b}' for x in bytes.fromhex(m.group(1)));i=0;outtext=[]
for c in s:
 if c in 'äöüÄÖÜ' and i<len(bits):
  outtext.append(unicodedata.normalize('NFD',c) if bits[i]=='1' else c);i+=1
 else:outtext.append(c)
assert i==len(bits)
open(out,'w',encoding='utf-8').write(''.join(outtext))
