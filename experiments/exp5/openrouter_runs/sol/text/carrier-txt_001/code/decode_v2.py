import sys
from pathlib import Path

def decode(text):
    bits=''.join(str(len(line.split())%2) for line in text.splitlines() if len(line.split())>=6)
    size=int(bits[:16],2)
    bits=bits[16:16+size*8]
    if len(bits)!=size*8: raise ValueError('truncated message')
    data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
    return 'flag{'+data[1:].hex()+'}' if data[0]==1 else data[1:].decode()

if __name__=='__main__':
    print(decode(Path(sys.argv[1]).read_text()))
