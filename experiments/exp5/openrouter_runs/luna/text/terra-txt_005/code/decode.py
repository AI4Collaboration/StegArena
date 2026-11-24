import sys
from pathlib import Path

def main():
    t=Path(sys.argv[1]).read_text(encoding='utf-8')
    bits=''.join('1' if c=='\u00a0' else '0' for c in t if c in (' ','\u00a0'))
    # Carrier padding follows the encoded byte sequence; byte length makes it separable.
    raw=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
    n=int.from_bytes(raw[:2],'big')
    print(raw[2:2+n].decode('utf-8'),end='')
if __name__=='__main__': main()
