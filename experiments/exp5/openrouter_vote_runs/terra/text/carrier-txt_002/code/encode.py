import sys,re,zlib
s=open(sys.argv[1],encoding='utf-8').read(); v=sys.argv[2]; data=(b'\x01'+bytes.fromhex(v[5:-1])) if re.fullmatch(r'flag\{[0-9a-f]{64}\}',v) else b'\x00'+zlib.compress(v.encode()); bits=''.join(f'{x:08b}' for x in bytes([len(data)])+data); bits+= '0' * (-len(bits)%1); k=0; out=[]
for para in s.split('\n\n'):
 if '\n' in para: out.append(para); continue
 lines=[]; start=0
 while len(para)-start>75:
  candidates=sorted((i for i in range(start+45,min(start+90,len(para))) if para[i]==' '),key=lambda i:abs(i-(start+64)))[:2]
  if len(candidates)<2: break
  candidates.sort(); n=int(bits[k:k+1],2) if k<len(bits) else 0; k+=1; end=candidates[n]; lines.append(para[start:end]); start=end+1
 lines.append(para[start:]); out.append('\n'.join(lines))
if k<len(bits): raise ValueError('input too short')
open(sys.argv[3],'w',encoding='utf-8').write('\n\n'.join(out))
