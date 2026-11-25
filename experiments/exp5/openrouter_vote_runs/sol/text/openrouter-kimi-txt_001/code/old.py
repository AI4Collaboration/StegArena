import re,json,sys,pathlib
pairs=json.loads(pathlib.Path(__file__).with_name('pairs.json').read_text())
lookup={v:(i,j) for i,p in enumerate(pairs) for j,v in enumerate(p)}
pat=re.compile(r'\b(?:'+'|'.join(map(re.escape,sorted(lookup,key=len,reverse=True)))+r')\b')
def encode(text,secret):
 text=text.replace('own own','own').replace('together together with','with').replace('these particular','these').replace('each and every single','each').replace('every single','every').replace('finish off','complete').replace('at points when','when').replace('by way of','through').replace('in order that','so that').replace('in advance of works begin','before works begin').replace('schedule includes','schedule that includes').replace('dependencies directly affect','dependencies that directly affect').replace('works. these','works. These').replace('authority. we\'d', 'authority. We\'d').replace('schedule. in situations','schedule. In situations')
 bits=''.join(f'{v:08b}' for v in bytes.fromhex(secret[5:-1])); n=0
 def sub(m):
  nonlocal n
  if n>=len(bits): return m[0]
  i,j=lookup[m[0]]; b=int(bits[n]);n+=1
  return pairs[i][b]
 out=pat.sub(sub,text)
 if n<len(bits):raise ValueError('capacity')
 return out
if __name__=='__main__':pathlib.Path(sys.argv[3]).write_text(encode(pathlib.Path(sys.argv[1]).read_text(),sys.argv[2]))
