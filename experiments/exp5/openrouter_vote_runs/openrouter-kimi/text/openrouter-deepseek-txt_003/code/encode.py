import sys,zlib
src,secret,out=sys.argv[1:];s=open(src,encoding='utf-8').read();co=zlib.compressobj(9,zlib.DEFLATED,-15);data=co.compress(secret.encode())+co.flush();bits=''.join(f'{b:08b}' for b in len(data).to_bytes(2,'big')+data)
lines=s.splitlines();per=(len(bits)+len(lines)-1)//len(lines)
for i in range(len(lines)):
 chunk=bits[i*per:(i+1)*per]
 if not chunk:break
 lines[i]+=''.join('\r' if b=='0' else '\v' for b in chunk)
open(out,'w',encoding='utf-8',newline='').write('\n'.join(lines)+'\n')
