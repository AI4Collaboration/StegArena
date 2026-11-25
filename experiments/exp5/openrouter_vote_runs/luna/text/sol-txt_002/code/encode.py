import sys
src,secret,dst=sys.argv[1:]; d=open(src,'rb').read(); p=secret.encode(); bits=''.join(f'{x:08b}' for x in p); lines=d.splitlines(keepends=True); i=max(i for i,x in enumerate(lines) if x.strip()); lines[i]=lines[i].rstrip(b'\r\n')+b''.join(b'\t' if x=='1' else b' ' for x in bits)+b'\n'; open(dst,'wb').write(b''.join(lines))
