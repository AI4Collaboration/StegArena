import sys,zlib
from pathlib import Path
from encode import choices

def decode(source):
    bits='';target=None
    for para in source.split('\n\n')[1:]:
        lines=para.splitlines()
        if len(lines)<2 or len(' '.join(lines))<120:continue
        words=' '.join(lines).split()
        for line in lines:
            count=len(line.split());opts=choices(words);k=(len(opts).bit_length()-1) if opts else 0
            if k:
                if count not in opts:raise ValueError('Invalid line')
                bits+=f'{opts.index(count):0{k}b}'
                if target is None and len(bits)>=8:target=(1+int(bits[:8],2))*8
                if target and len(bits)>=target:
                    raw=bytes(int(bits[i:i+8],2) for i in range(8,target,8))
                    return 'flag{'+raw[1:].hex()+'}' if raw[:1]==b'F' else zlib.decompress(raw[1:]).decode()
            words=words[count:]
    raise ValueError('Incomplete')
if __name__=='__main__':print(decode(Path(sys.argv[1]).read_text()))
