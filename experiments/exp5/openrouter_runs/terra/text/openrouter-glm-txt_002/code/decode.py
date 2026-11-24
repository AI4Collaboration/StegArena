import sys,zlib

def choices(s):
    a=[i for i,c in enumerate(s) if c==' ' and 45<=i<=110]
    return sorted(sorted(a,key=lambda i:(abs(i-78),i))[:4])

def main():
    text=open(sys.argv[1],encoding='utf8').read(); bits=''; needed=None
    for para in text.split('\n\n')[1:]:
        lines=para.splitlines()
        for j,line in enumerate(lines[:-1]):
            rest=' '.join(lines[j:]); opts=choices(rest)
            if len(rest)<=110 or len(opts)<4 or len(line) not in opts: break
            bits+=f'{opts.index(len(line)):02b}'
            if needed is None and len(bits)>=16: needed=16+int(bits[:16],2)*8
            if needed is not None and len(bits)>=needed:
                b=bytes(int(bits[i:i+8],2) for i in range(16,needed,8))
                print('flag{'+b[1:].hex()+'}' if b[:1]==b'F' else zlib.decompress(b[1:]).decode()); return
    raise ValueError('incomplete message')
if __name__=='__main__':main()
