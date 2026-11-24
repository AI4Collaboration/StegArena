import sys,zlib

def choices(s):
    a=[i for i,c in enumerate(s) if c==' ' and 45<=i<=110]
    return sorted(sorted(a,key=lambda i:(abs(i-78),i))[:4])

def main():
    text=open(sys.argv[1],encoding='utf8').read()
    secret=sys.argv[2]
    if secret.startswith('flag{') and secret.endswith('}'):
        try: payload=b'F'+bytes.fromhex(secret[5:-1])
        except ValueError: payload=b'Z'+zlib.compress(secret.encode(),9)
    else: payload=b'Z'+zlib.compress(secret.encode(),9)
    bits=f'{len(payload):016b}'+''.join(f'{b:08b}' for b in payload)
    bits += '0'*(-len(bits)%2)
    pos=0; paras=[]
    for para in text.split('\n\n'):
        if '\n' in para.strip():
            paras.append(para); continue
        s=' '.join(para.split()); lines=[]
        while len(s)>110:
            opts=choices(s)
            if len(opts)<4: break
            n=int(bits[pos:pos+2],2) if pos<len(bits) else min(range(4),key=lambda x:abs(opts[x]-78))
            pos+=2
            i=opts[n]; lines.append(s[:i]); s=s[i+1:]
        lines.append(s); paras.append('\n'.join(lines))
    if pos<len(bits): raise ValueError(f'insufficient capacity {pos}/{len(bits)}')
    open(sys.argv[3],'w',encoding='utf8').write('\n\n'.join(paras))
if __name__=='__main__':main()
